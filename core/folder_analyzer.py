"""Folder size and immediate-content analysis."""
from __future__ import annotations

from pathlib import Path
import os
from core.scanner import is_symlink_or_junction
from typing import Callable


def analyze_folder(folder: str, cancel_callback: Callable[[], bool] | None = None) -> dict:
    path = Path(folder)
    if not path.exists() or not path.is_dir():
        raise ValueError("Folder does not exist or is inaccessible")
    size = 0
    file_count = 0
    subfolder_count = 0
    skipped: list[str] = []

    def walk(directory: str) -> None:
        nonlocal size, file_count, subfolder_count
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
                        if entry.is_symlink():
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            subfolder_count += 1
                            walk(entry.path)
                        elif entry.is_file(follow_symlinks=False):
                            file_count += 1
                            size += entry.stat(follow_symlinks=False).st_size
                    except (PermissionError, FileNotFoundError, OSError):
                        skipped.append(getattr(entry, "path", directory))
        except (PermissionError, FileNotFoundError, OSError):
            skipped.append(directory)

    walk(str(path))
    return {"name": path.name or str(path), "path": str(path), "size": size,
            "file_count": file_count, "subfolder_count": subfolder_count,
            "skipped_paths": skipped}


def analyze_children(folder: str, cancel_callback: Callable[[], bool] | None = None) -> list[dict]:
    path = Path(folder)
    children: list[dict] = []
    if not path.exists():
        return children
    try:
        with os.scandir(path) as entries:
            for entry in entries:
                if cancel_callback and cancel_callback():
                    break
                try:
                    if entry.is_dir(follow_symlinks=False) and not entry.is_symlink():
                        children.append(analyze_folder(entry.path, cancel_callback))
                except (PermissionError, OSError):
                    children.append({"name": entry.name, "path": entry.path, "size": 0,
                                     "file_count": 0, "subfolder_count": 0,
                                     "skipped_paths": [entry.path], "inaccessible": True})
    except (PermissionError, OSError):
        pass
    return children
