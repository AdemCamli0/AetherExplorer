"""Background folder size worker."""
from PySide6.QtCore import QObject, Signal, Slot

from core.folder_analyzer import analyze_children


class SizeWorker(QObject):
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self, folder: str):
        super().__init__()
        self.folder = folder

    @Slot()
    def run(self) -> None:
        try:
            self.finished.emit(analyze_children(self.folder))
        except Exception as exc:
            self.failed.emit(str(exc))
