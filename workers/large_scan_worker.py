"""Streaming background scan for large files across selected drives."""
from __future__ import annotations

from threading import Event
from time import monotonic
from PySide6.QtCore import QObject, Signal, Slot

from core.scanner import classify_system_file, scan_directory


class LargeScanWorker(QObject):
    files_found = Signal(object)
    progress = Signal(str, int, int)
    finished = Signal(int, int, int, bool)
    failed = Signal(str)

    def __init__(self, roots: list[str], minimum_size: int):
        super().__init__()
        self.roots = roots
        self.minimum_size = minimum_size
        self._cancel_event = Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    @Slot()
    def run(self) -> None:
        files_seen = 0
        large_files_found = 0
        skipped_paths = 0
        batch: list[dict] = []
        last_batch_emit = monotonic()

        def emit_batch() -> None:
            nonlocal last_batch_emit
            if batch:
                self.files_found.emit(batch.copy())
                batch.clear()
                last_batch_emit = monotonic()

        try:
            for root in self.roots:
                if self._cancel_event.is_set():
                    break

                def collect_file(item: dict) -> None:
                    nonlocal large_files_found, last_batch_emit
                    if item["size"] < self.minimum_size:
                        return
                    system_type, system_reason = classify_system_file(item["path"], item["name"])
                    item["system_type"] = system_type
                    item["system_reason"] = system_reason
                    batch.append(item)
                    large_files_found += 1
                    now = monotonic()
                    if large_files_found == 1 or len(batch) >= 10 or now - last_batch_emit >= 0.15:
                        emit_batch()

                def report_progress(path: str, count: int) -> None:
                    if batch and monotonic() - last_batch_emit >= 0.15:
                        emit_batch()
                    self.progress.emit(path, files_seen + count, large_files_found)

                result = scan_directory(
                    root,
                    cancel_callback=self._cancel_event.is_set,
                    progress_callback=report_progress,
                    collect_files=False,
                    file_callback=collect_file,
                )
                files_seen += result.file_count
                skipped_paths += len(result.skipped_paths)
                emit_batch()
                self.progress.emit(root, files_seen, large_files_found)
            self.finished.emit(files_seen, large_files_found, skipped_paths, self._cancel_event.is_set())
        except Exception as exc:
            self.failed.emit(str(exc))
