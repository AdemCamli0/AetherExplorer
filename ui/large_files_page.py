from datetime import datetime

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSpinBox, QLineEdit,
    QPushButton, QProgressBar, QTableWidgetItem, QListWidget, QListWidgetItem,
    QHeaderView,
)

from core.file_operations import reveal_in_explorer
from ui.widgets.data_table import DataTable
from ui.widgets.elided_label import ElidedLabel
from workers.large_scan_worker import LargeScanWorker


class LargeFilesPage(QWidget):
    summary_changed = Signal(int)
    MAX_DISPLAYED_RESULTS = 5000

    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.database = database
        self.drives: list = []
        self.results: list[dict] = []
        self._thread: QThread | None = None
        self._worker: LargeScanWorker | None = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("Large Files")
        title.setObjectName("pageTitle")
        layout.addWidget(title)

        controls = QHBoxLayout()
        controls.addWidget(QLabel("Minimum size (MB)"))
        self.minimum = QSpinBox()
        self.minimum.setObjectName("largeMinimum")
        self.minimum.setRange(1, 100000)
        self.minimum.setValue(int(database.get_setting("minimum_large_size_mb", "100")))
        self.minimum.setToolTip("Only show files at least this large.")
        controls.addWidget(self.minimum)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search file name")
        self.search.setToolTip("Filter the large-file results currently shown.")
        controls.addWidget(self.search)
        self.scan_button = QPushButton("Scan selected drives")
        self.scan_button.setToolTip("Scan checked drives and add matching files as they are discovered.")
        self.cancel_button = QPushButton("Cancel")
        self.cancel_button.setToolTip("Stop the current scan safely. Results found so far will remain visible.")
        self.cancel_button.setEnabled(False)
        controls.addWidget(self.scan_button)
        controls.addWidget(self.cancel_button)
        layout.addLayout(controls)

        layout.addWidget(QLabel("Drives to scan"))
        self.drive_list = QListWidget()
        self.drive_list.setToolTip("Check the drives to include in this scan.")
        self.drive_list.setMaximumHeight(90)
        layout.addWidget(self.drive_list)

        self.status = ElidedLabel("Select one or more drives to scan.")
        self.status.setObjectName("muted")
        self.status.setMinimumHeight(24)
        layout.addWidget(self.status)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        self.table = DataTable([
            "File name", "Size", "Disk size", "Extension", "File type", "Path", "Modified"
        ])
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.table.sort_by_column(1, Qt.SortOrder.DescendingOrder)
        layout.addWidget(self.table)

        self.scan_button.clicked.connect(self.scan)
        self.cancel_button.clicked.connect(self.cancel)
        self.search.textChanged.connect(self.filter_rows)
        self.table.doubleClicked.connect(self.reveal_selected)

    def set_drives(self, drives) -> None:
        self.drives = list(drives)
        self.drive_list.clear()
        for drive in self.drives:
            label = f"{drive.device}  {drive.label or drive.mountpoint}"
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, drive.mountpoint)
            item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(Qt.CheckState.Checked)
            self.drive_list.addItem(item)

    def scan(self) -> None:
        if self._thread is not None:
            return
        roots = [
            self.drive_list.item(index).data(Qt.ItemDataRole.UserRole)
            for index in range(self.drive_list.count())
            if self.drive_list.item(index).checkState() == Qt.CheckState.Checked
        ]
        if not roots:
            self.status.setFullText("Choose at least one drive before starting the scan.")
            return

        self.results.clear()
        self.table.setRowCount(0)
        self.scan_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.drive_list.setEnabled(False)
        self.progress.setRange(0, 0)
        self.progress.setVisible(True)
        self.status.setFullText("Preparing scan… results will appear as files are found.")

        self._thread = QThread(self)
        self._worker = LargeScanWorker(roots, self.minimum.value() * 1024 * 1024)
        self._worker.moveToThread(self._thread)
        self._thread.started.connect(self._worker.run)
        self._worker.files_found.connect(self._files_found)
        self._worker.progress.connect(self._scan_progress)
        self._worker.finished.connect(self._scan_finished)
        self._worker.failed.connect(self._scan_failed)
        self._worker.finished.connect(self._thread.quit)
        self._worker.failed.connect(self._thread.quit)
        self._thread.finished.connect(self._worker.deleteLater)
        self._thread.finished.connect(self._thread_stopped)
        self._thread.start()

    def cancel(self) -> None:
        if self._worker is None:
            return
        self._worker.cancel()
        self.cancel_button.setEnabled(False)
        self.status.setFullText("Cancelling scan… waiting for the current directory operation to finish.")

    def _files_found(self, files: list[dict]) -> None:
        remaining = self.MAX_DISPLAYED_RESULTS - len(self.results)
        if remaining <= 0:
            return
        self.results.extend(files[:remaining])
        if not self.search.text():
            self._append_rows(files[:remaining])
        else:
            self.filter_rows()
        if self.table.rowCount():
            self.table.sort_by_column(self.table._sort_column or 1, self.table._sort_order)

    def _append_rows(self, files: list[dict]) -> None:
        for item in files:
            index = self.table.rowCount()
            if index >= self.MAX_DISPLAYED_RESULTS:
                break
            self.table.insertRow(index)
            values = [
                item["name"], self.format_size(item["size"]),
                self.format_size(item.get("disk_size", item["size"])), item["extension"],
                item.get("system_type", "User"), item["path"],
                self.format_modified(item.get("modified")),
            ]
            for column, value in enumerate(values):
                if column in (1, 2):
                    cell = QTableWidgetItem(value)
                    cell.setData(
                        Qt.ItemDataRole.UserRole,
                        item["size"] if column == 1 else item.get("disk_size", item["size"]),
                    )
                else:
                    cell = QTableWidgetItem(value)
                if column == 4:
                    cell.setToolTip(item.get("system_reason", "Regular file"))
                else:
                    cell.setToolTip(value)
                self.table.setItem(index, column, cell)

    def _scan_progress(self, path: str, files_seen: int, large_files_found: int) -> None:
        shown = min(large_files_found, self.MAX_DISPLAYED_RESULTS)
        self.status.setFullText(
            f"Scanning {path} • {files_seen:,} files checked • "
            f"{large_files_found:,} large files found ({shown:,} shown)"
        )

    def _scan_finished(self, files_seen: int, large_files_found: int,
                       skipped_paths: int, cancelled: bool) -> None:
        self._worker.cancel()
        self._thread.quit()
        self.filter_rows()
        self.progress.setVisible(False)
        self.summary_changed.emit(large_files_found)
        if cancelled:
            status = f"Scan cancelled • {files_seen:,} files checked • {len(self.results):,} results retained"
        else:
            status = f"Scan complete • {files_seen:,} files checked • {large_files_found:,} large files found"
        if skipped_paths:
            status += f" • {skipped_paths:,} inaccessible paths skipped"
        if large_files_found > self.MAX_DISPLAYED_RESULTS:
            status += f" • showing the first {self.MAX_DISPLAYED_RESULTS:,} results"
        self.status.setFullText(status)

    def _scan_failed(self, message: str) -> None:
        self.progress.setVisible(False)
        self.status.setFullText(f"Scan failed: {message}")
        if self._thread is not None:
            self._thread.quit()

    def _thread_stopped(self) -> None:
        self._worker = None
        self._thread = None
        self.scan_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.drive_list.setEnabled(True)

    def filter_rows(self) -> None:
        query = self.search.text().casefold()
        sort_column = self.table._sort_column if hasattr(self, "table") else 1
        sort_column = 1 if sort_column is None else sort_column
        sort_keys = {
            0: lambda item: item["name"].casefold(),
            1: lambda item: item["size"],
            2: lambda item: item.get("disk_size", item["size"]),
            3: lambda item: item["extension"].casefold(),
            4: lambda item: item.get("system_type", "User").casefold(),
            5: lambda item: item["path"].casefold(),
            6: lambda item: self.format_modified(item.get("modified")),
        }
        items = sorted(
            self.results,
            key=sort_keys.get(sort_column, sort_keys[1]),
            reverse=self.table._sort_order == Qt.SortOrder.DescendingOrder,
        )
        if query:
            items = [item for item in items if query in item["name"].casefold()]
        self.table.setRowCount(0)
        self._append_rows(items)
        for column, width in enumerate((420, 110, 110, 100, 110, 180, 150)):
            self.table.setColumnWidth(column, width)

    @staticmethod
    def format_size(value: int) -> str:
        size = float(value)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if size < 1024 or unit == "TB":
                return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
            size /= 1024
        return f"{size:.1f} TB"

    @staticmethod
    def format_modified(timestamp: float | None) -> str:
        if timestamp is None:
            return ""
        try:
            return datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d %H:%M")
        except (OSError, OverflowError, ValueError):
            return ""

    def reveal_selected(self) -> None:
        row = self.table.currentRow()
        if row >= 0:
            reveal_in_explorer(self.table.item(row, 5).text())
