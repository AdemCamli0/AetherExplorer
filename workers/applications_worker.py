"""Background worker for registry enumeration and optional directory-size estimates."""
from threading import Event
from PySide6.QtCore import QObject, Signal, Slot

from core.application_manager import get_installed_applications


class ApplicationsWorker(QObject):
    applications_discovered = Signal(object)
    application_updated = Signal(object)
    finished = Signal(object)
    failed = Signal(str)

    def __init__(self):
        super().__init__()
        self._cancel_event = Event()

    def cancel(self) -> None:
        self._cancel_event.set()

    @Slot()
    def run(self) -> None:
        try:
            self.finished.emit(get_installed_applications(
                self._cancel_event.is_set,
                self.application_updated.emit,
                self.applications_discovered.emit,
            ))
        except Exception as exc:
            self.failed.emit(str(exc))
