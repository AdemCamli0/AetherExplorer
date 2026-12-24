"""SQLite persistence for settings and operation history."""
from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class Database:
    def __init__(self, path: Path):
        self.path = path
        self.initialize()

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connection() as con:
            con.executescript("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                operation_type TEXT NOT NULL,
                original_path TEXT,
                new_path TEXT,
                operation_date TEXT NOT NULL,
                status TEXT NOT NULL,
                error_details TEXT,
                undo_supported INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS scan_cache (
                key TEXT PRIMARY KEY,
                payload TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """)
            defaults = {
                "theme": "Dark", "startup_page": "Dashboard",
                "default_exclusions": "Windows,Program Files,Program Files (x86),node_modules,.git",
                "minimum_large_size_mb": "100", "scan_cache_enabled": "True",
                "automatic_refresh": "False",
            }
            con.executemany("INSERT OR IGNORE INTO settings(key,value) VALUES (?,?)", defaults.items())

    def get_setting(self, key: str, default: str = "") -> str:
        with self.connection() as con:
            row = con.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
            return row["value"] if row else default

    def set_setting(self, key: str, value: str) -> None:
        with self.connection() as con:
            con.execute("INSERT INTO settings(key,value) VALUES (?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value", (key, value))

    def add_history(self, operation_type: str, original_path: str | None, new_path: str | None,
                    status: str, error_details: str = "", undo_supported: bool = False) -> int:
        import datetime
        with self.connection() as con:
            cursor = con.execute("""
                INSERT INTO history(operation_type,original_path,new_path,operation_date,status,error_details,undo_supported)
                VALUES (?,?,?,?,?,?,?)
            """, (operation_type, original_path, new_path, datetime.datetime.now().isoformat(), status,
                  error_details, int(undo_supported)))
            return int(cursor.lastrowid)

    def history_rows(self) -> list[dict]:
        with self.connection() as con:
            return [dict(row) for row in con.execute("SELECT * FROM history ORDER BY operation_date DESC")]
