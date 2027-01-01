"""Application configuration helpers."""
from __future__ import annotations

from pathlib import Path

APP_NAME = "Aether Explorer"
APP_VERSION = "1.0.0"
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path.home() / "AppData" / "Local" / "AetherExplorer"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "aether_explorer.db"
CACHE_DIR = DATA_DIR / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)
