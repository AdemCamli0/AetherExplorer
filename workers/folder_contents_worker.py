"""Background worker for folder sizes and immediate file listings."""
from __future__ import annotations

import os
from datetime import datetime
from pathlib import Path
from threading import Event
from PySide6.QtCore import QObject, Signal, Slot

from core.folder_analyzer import analyze_children


class FolderContentsWorker(QObject):
    finished = Signal(str, object, object, str)

    def __init__(self, folder: str):
        super().__init__()
        self.folder = folder
        self._cancel_event = Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    @Slot()
    def run(self) -> None:
        if self._cancel_event.is_set():
            self.finished.emit(self.folder, [], [], "")
            return
        try:
            folders = analyze_children(self.folder, self._cancel_event.is_set)
            files = []
            with os.scandir(self.folder) as entries:
                for entry in entries:
                    if self._cancel_event.is_set():
                        break
                    try:
                        if entry.is_file(follow_symlinks=False):
                            stat = entry.stat(follow_symlinks=False)
                            files.append({
                                "name": entry.name,
                                "extension": Path(entry.name).suffix.lower(),
                                "size": stat.st_size,
                                "path": entry.path,
                                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                            })
                    except OSError:
                        continue
            self.finished.emit(self.folder, folders, files, "")
        except (OSError, PermissionError) as exc:
            self.finished.emit(self.folder, [], [], str(exc))
