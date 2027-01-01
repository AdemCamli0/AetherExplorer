from datetime import datetime
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout,
                               QScrollArea, QFrame, QComboBox, QProgressBar)

from workers.scan_worker import ScanWorker
from ui.widgets.drive_card import DriveCard
from ui.widgets.elided_label import ElidedLabel
from ui.widgets.storage_chart import StorageChart
from ui.category_files_dialog import CategoryFilesDialog


class Dashboard(QWidget):
    drive_selected = Signal(str)

    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.database = database
        self.last_scan = None
        self.category_sizes = {}
        self.category_files = {}
        self.category_file_counts = {}
        self._pending_scan_root = None
        self._active_scan_root = None
        self._scan_thread = None
        self._scan_worker = None
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("Dashboard")
        title.setObjectName("pageTitle")
        self.layout.addWidget(title)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 8, 0, 0)

        subtitle = QLabel("Disk overview")
        subtitle.setObjectName("sectionTitle")
        body_layout.addWidget(subtitle)
        self.drive_grid = QGridLayout()
        body_layout.addLayout(self.drive_grid)
        self.drive_status = QLabel("Discovering drives…")
        self.drive_status.setObjectName("muted")
        body_layout.addWidget(self.drive_status)

        summary_title = QLabel("Scan summary")
        summary_title.setObjectName("sectionTitle")
        body_layout.addWidget(summary_title)
        self.summary_grid = QGridLayout()
        body_layout.addLayout(self.summary_grid)
        self.summary_labels = {}
        for index, label in enumerate(["Scanned files", "Scanned storage", "Installed apps", "Large files", "Last scan"]):
            card = QFrame()
            card.setObjectName("summaryCard")
            card_layout = QVBoxLayout(card)
            value = QLabel("—")
            value.setObjectName("summaryValue")
            caption = QLabel(label)
            caption.setObjectName("muted")
            card_layout.addWidget(value)
            card_layout.addWidget(caption)
            self.summary_grid.addWidget(card, 0, index)
            self.summary_labels[label] = value

        chart_header = QHBoxLayout()
        chart_header.addWidget(QLabel("Storage distribution"), 1)
        chart_header.setContentsMargins(0, 12, 0, 0)
        self.drive_choice = QComboBox()
        self.drive_choice.setMinimumWidth(230)
        self.drive_choice.setToolTip("Choose a drive to view its scanned storage distribution.")
        self.drive_choice.currentTextChanged.connect(self.scan_drive)
        chart_header.addWidget(self.drive_choice)
        body_layout.addLayout(chart_header)
        self.scan_status = ElidedLabel("A scan has not been run.")
        self.scan_status.setObjectName("muted")
        self.scan_status.setMinimumHeight(24)
        body_layout.addWidget(self.scan_status)
        self.scan_progress = QProgressBar()
        self.scan_progress.setVisible(False)
        body_layout.addWidget(self.scan_progress)
        self.chart = StorageChart()
        self.chart.category_clicked.connect(self.show_category_files)
        body_layout.addWidget(self.chart)
        body_layout.addStretch()
        scroll.setWidget(body)
        self.layout.addWidget(scroll)

    def set_drives(self, drives) -> None:
        while self.drive_grid.count():
            item = self.drive_grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.drive_status.setText("" if drives else "No accessible drives found.")
        self.drive_choice.blockSignals(True)
        self.drive_choice.clear()
        for index, drive in enumerate(drives):
            card = DriveCard(drive)
            card.clicked.connect(self.drive_selected.emit)
            self.drive_grid.addWidget(card, index // 3, index % 3)
            self.drive_choice.addItem(drive.mountpoint)
        self.drive_choice.blockSignals(False)

    def scan_drive(self, root: str) -> None:
        if not root:
            return
        if self._scan_thread is not None and self._scan_thread.isRunning():
            self._scan_worker.cancel()
            self._pending_scan_root = root
            self.scan_status.setFullText("Finishing the previous scan before starting another…")
            return
        self._pending_scan_root = None
        self._active_scan_root = root
        self.category_sizes = {}
        self.chart.set_data({})
        exclusions = tuple(self.database.get_setting("default_exclusions", "").split(","))
        self._scan_thread = QThread(self)
        self.category_files = {}
        self.category_file_counts = {}
        self._scan_worker = ScanWorker(
            root,
            exclusions,
            collect_files=False,
            collect_category_files=True,
        )
        self._scan_worker.moveToThread(self._scan_thread)
        self._scan_thread.started.connect(self._scan_worker.run)
        self._scan_worker.finished.connect(self._scan_finished)
        self._scan_worker.failed.connect(self._scan_failed)
        self._scan_worker.progress.connect(self._scan_progress)
        self._scan_worker.finished.connect(self._scan_thread.quit)
        self._scan_worker.failed.connect(self._scan_thread.quit)
        self._scan_thread.finished.connect(self._scan_worker.deleteLater)
        self._scan_thread.finished.connect(self._scan_thread_stopped)
        self.scan_progress.setRange(0, 0)
        self.scan_progress.setVisible(True)
        self.scan_status.setFullText(f"Scanning {root}…")
        self._scan_thread.start()

    def _scan_finished(self, result) -> None:
        if getattr(result, "root", "") != self._active_scan_root:
            return
        self.last_scan = datetime.now()
        self.category_sizes = result.category_sizes
        self.category_files = result.category_files
        self.category_file_counts = result.category_file_counts
        self.chart.set_data(result.category_sizes)
        self.summary_labels["Scanned files"].setText(f"{result.file_count:,}")
        from ui.widgets.drive_card import format_bytes
        self.summary_labels["Scanned storage"].setText(format_bytes(result.total_size))
        self.summary_labels["Last scan"].setText(self.last_scan.strftime("%Y-%m-%d %H:%M"))
        self.scan_progress.setVisible(False)
        self.scan_status.setFullText(
            f"Scan complete: {result.file_count:,} files"
            + (f" • {len(result.skipped_paths):,} inaccessible paths skipped" if result.skipped_paths else "")
        )

    def show_category_files(self, category: str) -> None:
        if not self.category_sizes or self.category_sizes.get(category, 0) <= 0:
            return
        dialog = CategoryFilesDialog(
            category,
            self.category_files.get(category, []),
            self.category_file_counts.get(category, 0),
            self,
        )
        dialog.exec()

    def set_installed_app_count(self, count: int) -> None:
        self.summary_labels["Installed apps"].setText(f"{count:,}")

    def set_large_file_count(self, count: int) -> None:
        self.summary_labels["Large files"].setText(f"{count:,}")

    def _scan_progress(self, path: str, count: int) -> None:
        self.scan_status.setFullText(f"Scanning {path} • {count:,} files")

    def _scan_failed(self, message: str) -> None:
        self.scan_progress.setVisible(False)
        self.scan_status.setFullText(f"Scan failed: {message}")

    def _scan_thread_stopped(self) -> None:
        self._scan_worker = None
        self._scan_thread = None
        self._active_scan_root = None
        if self._pending_scan_root:
            root = self._pending_scan_root
            self._pending_scan_root = None
            self.scan_drive(root)
