from pathlib import Path
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QComboBox, QPushButton, QMessageBox)
from app.database import Database
from core.file_operations import safe_move
from ui.widgets.data_table import DataTable


class HistoryPage(QWidget):
    def __init__(self, database: Database, parent=None):
        super().__init__(parent)
        self.database = database
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("History")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        controls = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search paths")
        controls.addWidget(self.search)
        self.operation_filter = QComboBox()
        self.operation_filter.addItems(["All", "Move", "Undo Move", "Scan"])
        controls.addWidget(self.operation_filter)
        refresh = QPushButton("Refresh")
        refresh.setToolTip("Reload recorded file operations.")
        refresh.clicked.connect(self.refresh)
        controls.addWidget(refresh)
        undo = QPushButton("Undo selected move")
        undo.setToolTip("Move the selected file back only if its original location is still available.")
        undo.clicked.connect(self.undo_selected)
        controls.addWidget(undo)
        layout.addLayout(controls)
        self.table = DataTable(["Operation", "Original", "New", "Date", "Status", "Error"])
        layout.addWidget(self.table)
        self.search.textChanged.connect(self.refresh)
        self.operation_filter.currentTextChanged.connect(self.refresh)
        self.refresh()

    def refresh(self) -> None:
        query = self.search.text().lower()
        operation = self.operation_filter.currentText()
        rows = self.database.history_rows()
        self.table.setRowCount(0)
        for row in rows:
            if operation != "All" and row["operation_type"] != operation:
                continue
            text = " ".join(str(row[key] or "") for key in ("operation_type", "original_path", "new_path", "error_details")).lower()
            if query and query not in text:
                continue
            index = self.table.rowCount()
            self.table.insertRow(index)
            values = [row["operation_type"], row["original_path"] or "", row["new_path"] or "", row["operation_date"], row["status"], row["error_details"] or ""]
            for col, value in enumerate(values):
                from PySide6.QtWidgets import QTableWidgetItem
                self.table.setItem(index, col, QTableWidgetItem(value))

    def undo_selected(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "History", "Select a move to undo.")
            return
        new_path = self.table.item(row, 2).text()
        original_path = self.table.item(row, 1).text()
        operation = self.table.item(row, 0).text()
        if operation != "Move" or not new_path or not original_path:
            QMessageBox.warning(self, "History", "The selected operation cannot be undone.")
            return
        destination = Path(original_path)
        source = Path(new_path)
        if not source.exists():
            QMessageBox.warning(self, "History", "The moved file no longer exists at its recorded destination.")
            return
        if destination.exists():
            QMessageBox.warning(self, "History", "The original destination now contains a file. Undo was cancelled safely.")
            return
        try:
            destination.parent.mkdir(parents=True, exist_ok=True)
            result = safe_move(str(source), str(destination), conflict="rename")
            self.database.add_history("Undo Move", str(source), str(result), "Success", undo_supported=False)
            QMessageBox.information(self, "History", "Move undone successfully.")
            self.refresh()
        except Exception as exc:
            self.database.add_history("Undo Move", str(source), original_path, "Failed", str(exc), False)
            QMessageBox.critical(self, "History", f"Undo failed: {exc}")
