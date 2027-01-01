from pathlib import Path
from PySide6.QtCore import QThread, Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
                               QComboBox, QTableWidgetItem, QProgressBar)

from core.file_operations import reveal_in_explorer
from workers.folder_contents_worker import FolderContentsWorker
from ui.widgets.breadcrumb import Breadcrumb
from ui.widgets.data_table import DataTable
from ui.widgets.treemap import Treemap


class DriveDetailPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        self.title = QLabel("Drive Analysis")
        self.title.setObjectName("pageTitle")
        layout.addWidget(self.title)
        self.info = QLabel()
        self.info.setObjectName("muted")
        layout.addWidget(self.info)
        nav = QHBoxLayout()
        self.breadcrumb = Breadcrumb()
        nav.addWidget(self.breadcrumb)
        open_button = QPushButton("Open in Explorer")
        open_button.setToolTip("Open this folder in Windows File Explorer.")
        open_button.clicked.connect(self.open_current)
        nav.addWidget(open_button)
        layout.addLayout(nav)
        self.sort = QComboBox()
        self.sort.addItems(["Largest first", "Smallest first", "Alphabetical", "Number of files"])
        layout.addWidget(self.sort)
        self.status = QLabel("Select a drive to analyze.")
        self.status.setObjectName("muted")
        layout.addWidget(self.status)
        self.scan_progress = QProgressBar()
        self.scan_progress.setRange(0, 0)
        self.scan_progress.setTextVisible(False)
        self.scan_progress.setFixedHeight(6)
        self.scan_progress.setVisible(False)
        layout.addWidget(self.scan_progress)
        self.folder_table = DataTable(["Folder", "Size", "Files", "Subfolders", "Full path"])
        folder_hint = QLabel("Click a folder row to open it")
        folder_hint.setObjectName("muted")
        folder_hint.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(folder_hint)
        layout.addWidget(self.folder_table)
        self.folder_table.setCursor(Qt.CursorShape.PointingHandCursor)
        self.file_table = DataTable(["File", "Extension", "Size", "Modified", "Full path"])
        layout.addWidget(self.file_table)
        self.treemap = Treemap()
        layout.addWidget(self.treemap)
        self.folder_table.clicked.connect(self.navigate_selected_folder)
        self.file_table.doubleClicked.connect(self.reveal_selected_file)
        self.folder_table.setToolTip("Click a folder row to open that folder.")
        self.file_table.setToolTip("Double-click a file row to reveal it in Windows File Explorer.")
        self.sort.currentTextChanged.connect(self.apply_folder_sort)
        self.current_path = ""
        self.drives = []
        self._thread = None
        self._worker = None
        self._pending_path = None

    def set_drives(self, drives) -> None:
        self.drives = list(drives)

    def open_drive(self, path: str) -> None:
        if not path:
            if self.drives:
                path = self.drives[0].mountpoint
            else:
                return
        self.current_path = path
        self.breadcrumb.set_path(path, self.navigate)
        drive = next((d for d in self.drives if path.lower().startswith(d.mountpoint.lower())), None)
        if drive:
            self.title.setText(f"Drive {drive.device} — {drive.label or 'Local Disk'}")
            self.info.setText(f"{drive.fstype or 'Unknown filesystem'} • {drive.percent:.0f}% used • {drive.total // (1024**3):,} GB total")
        self.navigate(path)

    def navigate(self, path: str) -> None:
        candidate = str(Path(path))
        self.current_path = candidate
        self.breadcrumb.set_path(candidate, self.navigate)
        if self._thread is not None:
            self._pending_path = candidate
            self._worker.cancel()
            self.status.setText("Stopping previous folder analysis…")
            return
        self._start_load(candidate)

    def _start_load(self, path: str) -> None:
        self.status.setText(f"Calculating folder sizes in {path}…")
        self.status.setObjectName("analysisStatus")
        self.status.setStyleSheet("")
        self.scan_progress.setVisible(True)
        self._thread = QThread(self)
        self._worker = FolderContentsWorker(path)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.finished.connect(self._contents_loaded)
        self._worker.finished.connect(self._thread.quit)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._worker_stopped)
        self._thread.start()

    def _contents_loaded(self, path: str, folders: list[dict], files: list[dict], error: str) -> None:
        if path != self.current_path or self._pending_path:
            return
        self.scan_progress.setVisible(False)
        self.status.setObjectName("muted")
        self.status.setStyleSheet("")
        if error:
            self.status.setText(f"Could not read folder: {error}")
            return
        self.folder_items = folders
        self.file_items = files
        self.apply_folder_sort()
        self.render_files()
        self.treemap.set_items(folders + files)
        self.status.setText(f"{len(folders):,} folders • {len(files):,} files")

    def _worker_stopped(self) -> None:
        self._worker = None
        self._thread = None
        if self._pending_path:
            path = self._pending_path
            self._pending_path = None
            self._start_load(path)

    def apply_folder_sort(self) -> None:
        items = list(getattr(self, "folder_items", []))
        mode = self.sort.currentText()
        if mode == "Smallest first": items.sort(key=lambda item: item["size"])
        elif mode == "Alphabetical": items.sort(key=lambda item: item["name"].casefold())
        elif mode == "Number of files": items.sort(key=lambda item: item["file_count"], reverse=True)
        else: items.sort(key=lambda item: item["size"], reverse=True)
        self.folder_table.setRowCount(0)
        for item in items:
            index = self.folder_table.rowCount()
            self.folder_table.insertRow(index)
            values = [item["name"], str(item["size"]), str(item["file_count"]), str(item["subfolder_count"]), item["path"]]
            for col, value in enumerate(values):
                table_item = QTableWidgetItem(value)
                if col == 1:
                    table_item.setData(Qt.ItemDataRole.UserRole, item["size"])
                elif col == 2:
                    table_item.setData(Qt.ItemDataRole.UserRole, item["file_count"])
                elif col == 3:
                    table_item.setData(Qt.ItemDataRole.UserRole, item["subfolder_count"])
                self.folder_table.setItem(index, col, table_item)

    def render_files(self) -> None:
        items = sorted(getattr(self, "file_items", []), key=lambda item: item["size"], reverse=True)
        self.file_table.setRowCount(0)
        for item in items:
            index = self.file_table.rowCount()
            self.file_table.insertRow(index)
            values = [item["name"], item["extension"], str(item["size"]), item["modified"], item["path"]]
            for col, value in enumerate(values):
                table_item = QTableWidgetItem(value)
                if col == 2:
                    table_item.setData(Qt.ItemDataRole.UserRole, item["size"])
                self.file_table.setItem(index, col, table_item)

    def navigate_selected_folder(self) -> None:
        row = self.folder_table.currentRow()
        if row >= 0:
            self.navigate(self.folder_table.item(row, 4).text())

    def reveal_selected_file(self) -> None:
        row = self.file_table.currentRow()
        if row >= 0:
            reveal_in_explorer(self.file_table.item(row, 4).text())

    def open_current(self) -> None:
        if self.current_path:
            reveal_in_explorer(self.current_path)
