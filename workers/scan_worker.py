"""Background directory scan worker."""
from threading import Event
from PySide6.QtCore import QObject, Signal, Slot

from core.scanner import scan_directory


class ScanWorker(QObject):
    progress = Signal(str, int)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(
        self,
        root: str,
        exclusions: tuple[str, ...] = (),
        *,
        collect_files: bool = True,
        collect_category_files: bool = False,
        category_file_limit: int = 2000,
    ):
        super().__init__()
        self.root = root
        self.exclusions = exclusions
        self.collect_files = collect_files
        self.collect_category_files = collect_category_files
        self.category_file_limit = category_file_limit
        self._cancel_event = Event()

    @Slot()
    def cancel(self) -> None:
        self._cancel_event.set()

    @Slot()
    def run(self) -> None:
        try:
            result = scan_directory(
                self.root,
                self.exclusions,
                cancel_callback=self._cancel_event.is_set,
                progress_callback=lambda path, count: self.progress.emit(path, count),
                collect_files=self.collect_files,
                collect_category_files=self.collect_category_files,
                category_file_limit=self.category_file_limit,
            )
            self.finished.emit(result)
        except Exception as exc:
            self.failed.emit(str(exc))
