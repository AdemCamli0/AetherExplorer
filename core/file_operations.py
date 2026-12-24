"""Safe filesystem operations and conflict handling."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


def validate_path(path: str) -> Path:
    candidate = Path(path).expanduser()
    if not str(candidate):
        raise ValueError("Path cannot be empty")
    return candidate


def available_destination(destination: Path) -> Path:
    if not destination.exists():
        return destination
    stem, suffix = destination.stem, destination.suffix
    index = 1
    while True:
        candidate = destination.with_name(f"{stem} ({index}){suffix}")
        if not candidate.exists():
            return candidate
        index += 1


def safe_move(source: str, destination: str, conflict: str = "rename") -> Path:
    source_path = validate_path(source)
    destination_path = validate_path(destination)
    if not source_path.exists() or not source_path.is_file():
        raise FileNotFoundError("Source file no longer exists")
    destination_path.parent.mkdir(parents=True, exist_ok=True)
    if destination_path.exists():
        if conflict == "skip":
            raise FileExistsError("Destination already exists")
        if conflict == "overwrite":
            raise PermissionError("Overwriting existing files is not allowed")
        destination_path = available_destination(destination_path)
    return Path(shutil.move(str(source_path), str(destination_path)))


def reveal_in_explorer(path: str) -> None:
    validated = validate_path(path)
    if not validated.exists():
        raise FileNotFoundError("Path no longer exists")
    if os.name == "nt":
        if validated.is_dir():
            os.startfile(str(validated))
        else:
            subprocess.run(["explorer", "/select,", str(validated)], check=False)
