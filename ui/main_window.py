from PySide6.QtCore import QThread
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QStackedWidget

from app.database import Database
from workers.drive_worker import DriveWorker
from ui.sidebar import Sidebar
from ui.dashboard import Dashboard
from ui.drives_page import DrivesPage
from ui.applications_page import ApplicationsPage
from ui.large_files_page import LargeFilesPage
from ui.organizer_page import OrganizerPage
from ui.history_page import HistoryPage
from ui.settings_page import SettingsPage
from ui.drive_detail_page import DriveDetailPage
from app.config import APP_NAME
from app.icon import create_app_icon
from app.theme import palette_for_theme, stylesheet_for_theme


class MainWindow(QMainWindow):
    def __init__(self, database: Database):
        super().__init__()
        self.database = database
        self.setWindowTitle(APP_NAME)
        self.setWindowIcon(create_app_icon())
        self.resize(1250, 800)
        self.setMinimumSize(950, 650)
        root = QWidget()
        layout = QHBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.sidebar = Sidebar()
        layout.addWidget(self.sidebar)
        self.stack = QStackedWidget()
        layout.addWidget(self.stack, 1)
        self.setCentralWidget(root)

        self.dashboard = Dashboard(database)
        self.drives = DrivesPage()
        self.applications = ApplicationsPage()
        self.large_files = LargeFilesPage(database)
        self.organizer = OrganizerPage(database)
        self.history = HistoryPage(database)
        self.settings = SettingsPage(database)
        self.drive_detail = DriveDetailPage()

        self.pages = {
            "Dashboard": self.dashboard,
            "Drives": self.drives,
            "Applications": self.applications,
            "Large Files": self.large_files,
            "Organizer": self.organizer,
            "History": self.history,
            "Settings": self.settings,
        }
        for page in self.pages.values():
            self.stack.addWidget(page)
        self.stack.addWidget(self.drive_detail)

        self.sidebar.page_selected.connect(self.select_page)
        self.settings.theme_changed.connect(self.apply_theme)
        self.dashboard.drive_selected.connect(self.open_drive_detail)
        self.drives.drive_selected.connect(self.open_drive_detail)
        self.applications.summary_changed.connect(self.dashboard.set_installed_app_count)
        self.large_files.summary_changed.connect(self.dashboard.set_large_file_count)
        self._drive_thread = None
        self._drive_worker = None
        startup = database.get_setting("startup_page", "Dashboard")
        if startup not in self.pages:
            startup = "Dashboard"
        self.select_page(startup)

    def start_drive_discovery(self) -> None:
        if self._drive_thread is not None:
            return
        self._drive_thread = QThread(self)
        self._drive_worker = DriveWorker()
        self._drive_worker.moveToThread(self._drive_thread)
        self._drive_thread.started.connect(self._drive_worker.run)
        self._drive_worker.finished.connect(self._drives_ready)
        self._drive_worker.failed.connect(self._drives_failed)
        self._drive_worker.finished.connect(self._drive_thread.quit)
        self._drive_worker.failed.connect(self._drive_thread.quit)
        self._drive_thread.finished.connect(self._drive_worker.deleteLater)
        self._drive_thread.finished.connect(self._drive_thread_stopped)
        self._drive_thread.start()

    def _drives_ready(self, drives) -> None:
        self.dashboard.set_drives(drives)
        self.drives.set_drives(drives)
        self.large_files.set_drives(drives)
        self.drive_detail.set_drives(drives)
        self.applications.load_if_needed()
        if drives:
            self.dashboard.scan_drive(drives[0].mountpoint)

    def _drives_failed(self, message: str) -> None:
        self.dashboard.drive_status.setText(f"Drive discovery failed: {message}")
        self.drives.status.setText(f"Drive discovery failed: {message}")
        self.large_files.status.setText(f"Drive discovery failed: {message}")

    def _drive_thread_stopped(self) -> None:
        self._drive_worker = None
        self._drive_thread = None

    def select_page(self, name: str) -> None:
        page = self.pages.get(name)
        if page:
            self.stack.setCurrentWidget(page)
            self.sidebar.select(name)
            if name == "Applications":
                self.applications.load_if_needed()

    def open_drive_detail(self, path: str) -> None:
        self.drive_detail.open_drive(path)
        self.stack.setCurrentWidget(self.drive_detail)
        self.sidebar.select("Drives")

    def apply_theme(self, theme: str) -> None:
        application = QApplication.instance()
        if application is not None:
            application.setStyleSheet(stylesheet_for_theme(theme))
            application.setPalette(palette_for_theme(theme))

    def closeEvent(self, event) -> None:
        active_workers = [
            (self._drive_worker, self._drive_thread),
            (self.applications._worker, self.applications._thread),
            (self.dashboard._scan_worker, self.dashboard._scan_thread),
            (self.large_files._worker, self.large_files._thread),
            (getattr(self.drive_detail, "_worker", None), self.drive_detail.__dict__.get("_thread")),
        ]
        active_workers = [
            (worker, thread)
            for worker, thread in active_workers
            if isinstance(thread, QThread)
        ]
        for worker, thread in active_workers:
            if worker is not None and hasattr(worker, "cancel"):
                worker.cancel()
            if thread is not None and thread.isRunning():
                thread.quit()
        for _, thread in active_workers:
            if thread is not None and thread.isRunning():
                thread.wait()
        event.accept()
