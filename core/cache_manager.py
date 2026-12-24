"""Lightweight cache helpers."""
from __future__ import annotations

from pathlib import Path


def clear_cache(directory: Path) -> int:
    removed = 0
    if not directory.exists():
        return 0
    for child in directory.iterdir():
        try:
            if child.is_file():
                child.unlink()
                removed += 1
        except OSError:
            continue
    return removed
