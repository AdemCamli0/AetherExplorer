from pathlib import Path
from PySide6.QtCore import QThread, QTimer, Qt, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QComboBox, QTableWidgetItem)
from workers.applications_worker import ApplicationsWorker
from core.file_operations import reveal_in_explorer
from ui.widgets.data_table import DataTable


class ApplicationsPage(QWidget):
    summary_changed = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("Installed Applications")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        controls = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search applications")
        self.search.setToolTip("Search application names and publishers.")
        controls.addWidget(self.search)
        self.sort = QComboBox()
        self.sort.addItems(["Name", "Size", "Publisher"])
        self.sort.setToolTip("Choose the primary order for the application list.")
        controls.addWidget(self.sort)
        refresh = QPushButton("Refresh")
        refresh.setToolTip("Reload installed applications and recalculate available size estimates.")
        refresh.clicked.connect(self.refresh)
        controls.addWidget(refresh)
        layout.addLayout(controls)
        self.status = QLabel("Loading applications…")
        self.status.setObjectName("muted")
        layout.addWidget(self.status)
        self.table = DataTable(["Application", "Publisher", "Version", "Size", "Size source", "Install location"])
        layout.addWidget(self.table)
        self.search.textChanged.connect(self.filter_rows)
        self.sort.currentTextChanged.connect(self.filter_rows)
        self.table.doubleClicked.connect(self.reveal_selected)
        self.apps = []
        self._apps_by_name: dict[str, dict] = {}
        self._thread = None
        self._worker = None
        self._loaded = False
        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(120)
        self._render_timer.timeout.connect(self.filter_rows)
        self.status.setText("Application details load when you open this page.")

    def refresh(self) -> None:
        if self._thread is not None:
            return
        self.apps = []
        self._apps_by_name.clear()
        self.table.setRowCount(0)
        self._loaded = False
        self.status.setText("Reading registry entries and estimating application sizes…")
        self._thread = QThread(self)
        self._worker = ApplicationsWorker()
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.applications_discovered.connect(self._on_discovered)
        self._worker.application_updated.connect(self._on_application_updated)
        self._worker.finished.connect(self._on_loaded)
        self._worker.failed.connect(self._on_failed)
        self._worker.finished.connect(self._thread.quit)
        self._worker.failed.connect(self._thread.quit)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._on_thread_stopped)
        self._thread.start()

    def load_if_needed(self) -> None:
        if not self._loaded:
            self.refresh()

    def _on_discovered(self, apps: list[dict]) -> None:
        self.apps = apps
        self._apps_by_name = {app["name"].casefold(): app for app in apps}
        self._loaded = True
        self.summary_changed.emit(len(self.apps))
        self.status.setText(
            f"{len(self.apps):,} applications found • calculating installed-folder sizes in the background…"
        )
        self.filter_rows()

    def _on_loaded(self, apps: list[dict]) -> None:
        self.apps = apps
        self._apps_by_name = {app["name"].casefold(): app for app in apps}
        self._loaded = True
        self.summary_changed.emit(len(self.apps))
        self.status.setText(f"{len(self.apps):,} applications found")
        self.filter_rows()

    def _on_application_updated(self, app: dict) -> None:
        self._apps_by_name[app["name"].casefold()] = app
        self.apps = list(self._apps_by_name.values())
        self.status.setText(
            f"Estimating application sizes… {app['name']} updated • {len(self.apps):,} applications listed"
        )
        if not self._render_timer.isActive():
            self._render_timer.start()

    def _on_failed(self, message: str) -> None:
        self.status.setText(f"Could not load applications: {message}")

    def _on_thread_stopped(self) -> None:
        self._thread = None
        self._worker = None

    def filter_rows(self) -> None:
        query = self.search.text().lower()
        sort = self.sort.currentText()
        apps = [app for app in self.apps if query in app["name"].lower() or query in app["publisher"].lower()]
        if sort == "Size":
            apps.sort(key=lambda app: app["size"], reverse=True)
        elif sort == "Publisher":
            apps.sort(key=lambda app: app["publisher"].casefold())
        else:
            apps.sort(key=lambda app: app["name"].casefold())
        rows = []
        for app in apps:
            size = "Unknown" if app["size_type"] == "Unknown" else self.format_size(app["size"])
            rows.append(([
                app["name"], app["publisher"], app["version"], size,
                app["size_type"], app["install_location"],
            ], app["size"]))
        self.table.setRowCount(0)
        for values, size_bytes in rows:
            index = self.table.rowCount()
            self.table.insertRow(index)
            for col, value in enumerate(values):
                table_item = QTableWidgetItem(value)
                if col == 3:
                    table_item.setData(Qt.ItemDataRole.UserRole, size_bytes)
                table_item.setToolTip(value)
                self.table.setItem(index, col, table_item)
        for col, width in enumerate((220, 180, 110, 100, 130, 300)):
            self.table.setColumnWidth(col, width)

    @staticmethod
    def format_size(value: int) -> str:
        if value <= 0:
            return "Unknown"
        size = float(value)
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def reveal_selected(self) -> None:
        row = self.table.currentRow()
        if row >= 0:
            path = self.table.item(row, 5).text()
            if path and Path(path).exists():
                reveal_in_explorer(path)
