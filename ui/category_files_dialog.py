from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog, QLabel, QLineEdit, QTableWidgetItem, QVBoxLayout

from core.file_operations import reveal_in_explorer
from ui.widgets.data_table import DataTable


class CategoryFilesDialog(QDialog):
    def __init__(
        self,
        category: str,
        files: list[dict],
        total_count: int,
        parent=None,
    ):
        super().__init__(parent)
        self.category = category
        self.files = files
        self.total_count = total_count
        self.setWindowTitle(f"{category} files")
        self.resize(900, 560)

        layout = QVBoxLayout(self)
        heading = QLabel(f"{category} files")
        heading.setObjectName("pageTitle")
        layout.addWidget(heading)
        self.status = QLabel()
        self.status.setObjectName("muted")
        layout.addWidget(self.status)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter by file name or path")
        self.search.setToolTip("Filter the files shown in this category.")
        layout.addWidget(self.search)
        self.table = DataTable(["File name", "Size", "Modified", "Path"])
        self.table.setColumnWidth(0, 220)
        self.table.setColumnWidth(1, 110)
        self.table.setColumnWidth(2, 160)
        layout.addWidget(self.table)

        self.search.textChanged.connect(self._render_files)
        self.table.doubleClicked.connect(self._reveal_selected)
        self._render_files()

    def _render_files(self) -> None:
        query = self.search.text().casefold()
        filtered = [
            item for item in self.files
            if query in item["name"].casefold() or query in item["path"].casefold()
        ]
        self.table.setRowCount(0)
        for item in filtered:
            row = self.table.rowCount()
            self.table.insertRow(row)
            modified = datetime.fromtimestamp(item["modified"]).strftime("%Y-%m-%d %H:%M")
            values = [
                item["name"],
                self._format_size(item["size"]),
                modified,
                item["path"],
            ]
            for column, value in enumerate(values):
                cell = QTableWidgetItem(value)
                if column == 1:
                    cell.setData(Qt.ItemDataRole.UserRole, item["size"])
                cell.setToolTip(value)
                self.table.setItem(row, column, cell)
        shown_count = len(self.files)
        if shown_count < self.total_count:
            self.status.setText(
                f"Showing {len(filtered):,} of {shown_count:,} listed files "
                f"({self.total_count:,} files in this category; listing capped at {shown_count:,}). "
                "Double-click a file to reveal it in Explorer."
            )
        else:
            self.status.setText(
                f"Showing {len(filtered):,} of {shown_count:,} files. "
                "Double-click a file to reveal it in Explorer."
            )

    def _reveal_selected(self) -> None:
        row = self.table.currentRow()
        if row >= 0:
            reveal_in_explorer(self.table.item(row, 3).text())

    @staticmethod
    def _format_size(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{value:.1f} {unit}"
            value /= 1024
        return f"{value:.1f} TB"
