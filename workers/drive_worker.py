"""Background drive discovery worker."""
from PySide6.QtCore import QObject, Signal, Slot

from core.drive_manager import list_drives


class DriveWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    @Slot()
    def run(self) -> None:
        try:
            self.finished.emit(list_drives())
        except Exception as exc:
            self.failed.emit(str(exc))
