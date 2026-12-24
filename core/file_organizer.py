"""Preview and execution helpers for file organization."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from core.scanner import categorize_extension

CATEGORY_DESTINATIONS = {
    "Images": "Images", "Videos": "Videos", "Audio": "Audio", "Documents": "Documents",
    "Archives": "Archives", "Executables": "Executables", "Development Files": "Development",
    "Other": "Other",
}


def build_preview(source: str, destination: str) -> list[dict]:
    source_path = Path(source)
    destination_path = Path(destination)
    if not source_path.exists() or not source_path.is_dir():
        return []
    preview: list[dict] = []
    for item in source_path.iterdir():
        if not item.is_file() or item.is_symlink():
            continue
        category = categorize_extension(item.suffix.lower())
        target_folder = destination_path / CATEGORY_DESTINATIONS.get(category, "Other")
        target = target_folder / item.name
        conflict = "None"
        if target.exists():
            conflict = "Exists - will be renamed safely"
        preview.append({"source": str(item), "destination": str(target), "name": item.name,
                        "size": item.stat().st_size, "conflict": conflict,
                        "category": category, "modified": datetime.fromtimestamp(item.stat().st_mtime).isoformat()})
    return preview
