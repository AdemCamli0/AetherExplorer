"""Efficient, read-only filesystem scanning engine."""
from __future__ import annotations

import os
import heapq
from itertools import count
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable

CATEGORY_EXTENSIONS = {
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".tiff", ".ico"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm", ".m4v", ".flv"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a", ".wma"},
    "Documents": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf", ".csv"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".iso"},
    "Executables": {".exe", ".msi", ".bat", ".cmd", ".ps1"},
    "Development Files": {".py", ".js", ".ts", ".tsx", ".jsx", ".java", ".c", ".cpp", ".h", ".cs", ".html", ".css", ".json", ".xml", ".yaml", ".yml", ".sql", ".rs", ".go"},
}


@dataclass
class ScanResult:
    root: str = ""
    files: list[dict] = field(default_factory=list)
    file_count: int = 0
    total_size: int = 0
    category_sizes: dict[str, int] = field(default_factory=dict)
    category_files: dict[str, list[dict]] = field(default_factory=dict)
    category_file_counts: dict[str, int] = field(default_factory=dict)
    skipped_paths: list[str] = field(default_factory=list)


def categorize_extension(extension: str) -> str:
    ext = extension.lower()
    for category, extensions in CATEGORY_EXTENSIONS.items():
        if ext in extensions:
            return category
    return "Other"


def get_disk_usage_size(path: str, logical_size: int) -> int:
    """Return Windows compressed/allocated size when available."""
    if os.name != "nt":
        return logical_size
    try:
        import ctypes
        from ctypes import wintypes
        function = ctypes.windll.kernel32.GetCompressedFileSizeW
        function.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(wintypes.DWORD)]
        function.restype = wintypes.DWORD
        high = wintypes.DWORD()
        low = function(path, ctypes.byref(high))
        if low == 0xFFFFFFFF:
            ctypes.windll.kernel32.SetLastError(0)
            low = function(path, ctypes.byref(high))
            if ctypes.windll.kernel32.GetLastError():
                return logical_size
        return (high.value << 32) | low
    except (OSError, AttributeError, TypeError):
        return logical_size


def classify_system_file(path: str, name: str) -> tuple[str, str]:
    """Identify Windows system/protected files without changing or opening them."""
    normalized = path.replace("/", "\\").casefold().rstrip("\\")
    basename = name.casefold()
    windows_root = os.environ.get("WINDIR", "").replace("/", "\\").casefold().rstrip("\\")

    if windows_root and (
        normalized == windows_root or normalized.startswith(windows_root + "\\")
    ):
        return "System", "Located inside the Windows system directory."
    if (
        normalized.endswith("\\windows")
        or "\\windows\\" in normalized
        or "\\system volume information\\" in normalized
        or "\\$recycle.bin\\" in normalized
        or "\\recovery\\" in normalized
        or "\\windowsapps\\" in normalized
    ):
        return "System", "Located inside a Windows system/protected directory."
    if basename in {"pagefile.sys", "hiberfil.sys", "swapfile.sys"}:
        return "System", "Windows paging or hibernation file."
    if os.name == "nt":
        try:
            import ctypes
            attrs = ctypes.windll.kernel32.GetFileAttributesW(path)
            if attrs != -1 and attrs & 0x4:
                return "System", "Windows system-file attribute is set."
        except (OSError, AttributeError):
            pass
    return "User", "Not marked as a Windows system/protected file."


def is_symlink_or_junction(path: str) -> bool:
    try:
        import ctypes
        import stat
        st = os.lstat(path)
        if stat.S_ISLNK(st.st_mode):
            return True
        if os.name == "nt":
            attrs = ctypes.windll.kernel32.GetFileAttributesW(path)
            if attrs != -1 and attrs & 0x400:
                return True
    except (OSError, AttributeError):
        pass
    return False


def scan_directory(root: str, exclusions: Iterable[str] = (), cancel_callback: Callable[[], bool] | None = None,
                   progress_callback: Callable[[str, int], None] | None = None,
                   collect_files: bool = True,
                   collect_category_files: bool = False,
                   category_file_limit: int = 2000,
                   file_callback: Callable[[dict], None] | None = None) -> ScanResult:
    root_path = Path(root)
    if not root_path.exists() or not root_path.is_dir():
        return ScanResult(skipped_paths=[root])
    exclusions_lower = {item.lower() for item in exclusions}
    categories = list(CATEGORY_EXTENSIONS) + ["Other"]
    result = ScanResult(
        root=str(root_path),
        category_sizes={name: 0 for name in categories},
        category_files={name: [] for name in categories} if collect_category_files else {},
        category_file_counts={name: 0 for name in categories} if collect_category_files else {},
    )
    file_limit = 500000
    category_file_limit = max(0, category_file_limit)
    category_file_heaps: dict[str, list[tuple[int, int, dict]]] = {
        name: [] for name in categories
    } if collect_category_files and category_file_limit else {}
    file_sequence = count()

    def walk(directory: str) -> None:
        if cancel_callback and cancel_callback():
            return
        if is_symlink_or_junction(directory):
            return
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    if cancel_callback and cancel_callback():
                        return
                    try:
                        name = entry.name
                        if any(excluded and excluded in name.lower() for excluded in exclusions_lower):
                            continue
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            walk(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            stat = entry.stat(follow_symlinks=False)
                            size = stat.st_size
                            ext = Path(entry.name).suffix.lower()
                            category = categorize_extension(ext)
                            result.file_count += 1
                            result.total_size += size
                            result.category_sizes[category] = result.category_sizes.get(category, 0) + size
                            if collect_category_files:
                                result.category_file_counts[category] += 1
                            file_info = {
                                "name": entry.name, "extension": ext, "size": size,
                                "path": entry.path, "modified": stat.st_mtime,
                                "disk_size": get_disk_usage_size(entry.path, size),
                            }
                            if collect_category_files and category_file_limit:
                                category_heap = category_file_heaps[category]
                                heap_entry = (size, next(file_sequence), file_info)
                                if len(category_heap) < category_file_limit:
                                    heapq.heappush(category_heap, heap_entry)
                                elif size > category_heap[0][0]:
                                    heapq.heapreplace(category_heap, heap_entry)
                            if file_callback:
                                file_callback(file_info)
                            if collect_files and len(result.files) < file_limit:
                                result.files.append(file_info)
                            if progress_callback and result.file_count % 500 == 0:
                                progress_callback(directory, result.file_count)
                    except (PermissionError, FileNotFoundError, OSError):
                        result.skipped_paths.append(getattr(entry, "path", directory))
        except (PermissionError, FileNotFoundError, OSError):
            result.skipped_paths.append(directory)

    walk(str(root_path))
    for category, category_heap in category_file_heaps.items():
        result.category_files[category] = [
            item for _, _, item in sorted(category_heap, key=lambda entry: entry[0], reverse=True)
        ]
    return result
