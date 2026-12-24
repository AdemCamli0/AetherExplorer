from pathlib import Path
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QFileDialog, QTableWidgetItem, QMessageBox)
from core.file_organizer import build_preview
from core.file_operations import safe_move
from app.database import Database
from ui.widgets.data_table import DataTable


class OrganizerPage(QWidget):
    def __init__(self, database: Database, parent=None):
        super().__init__(parent)
        self.database = database
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("File Organizer")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        source_row = QHBoxLayout()
        source_row.addWidget(QLabel("Source"))
        self.source = QLineEdit()
        source_row.addWidget(self.source)
        choose_source = QPushButton("Browse")
        choose_source.setToolTip("Choose the folder whose files should be included in the preview.")
        choose_source.clicked.connect(self.choose_source)
        source_row.addWidget(choose_source)
        layout.addLayout(source_row)
        destination_row = QHBoxLayout()
        destination_row.addWidget(QLabel("Destination"))
        self.destination = QLineEdit()
        destination_row.addWidget(self.destination)
        choose_destination = QPushButton("Browse")
        choose_destination.setToolTip("Choose the base folder where categorized folders will be created.")
        choose_destination.clicked.connect(self.choose_destination)
        destination_row.addWidget(choose_destination)
        layout.addLayout(destination_row)
        preview_button = QPushButton("Preview organization")
        preview_button.setToolTip("Review proposed file moves before changing anything.")
        preview_button.clicked.connect(self.preview)
        layout.addWidget(preview_button)
        self.table = DataTable(["File", "Size", "Category", "Original", "Destination", "Conflict"])
        layout.addWidget(self.table)
        apply_button = QPushButton("Confirm and organize")
        apply_button.setToolTip("Move the files shown in the preview. Existing files are renamed safely.")
        apply_button.clicked.connect(self.apply)
        layout.addWidget(apply_button)
        self.preview_items = []

    def choose_source(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Select source directory")
        if path:
            self.source.setText(path)

    def choose_destination(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Select destination directory")
        if path:
            self.destination.setText(path)

    def preview(self) -> None:
        self.preview_items = build_preview(self.source.text(), self.destination.text())
        self.table.setRowCount(0)
        for item in self.preview_items:
            index = self.table.rowCount()
            self.table.insertRow(index)
            values = [item["name"], str(item["size"]), item["category"], item["source"], item["destination"], item["conflict"]]
            for col, value in enumerate(values):
                self.table.setItem(index, col, QTableWidgetItem(value))
        if not self.preview_items:
            QMessageBox.information(self, "Preview", "No files were found or source/destination is invalid.")

    def apply(self) -> None:
        if not self.preview_items:
            QMessageBox.warning(self, "Organizer", "Create a preview first.")
            return
        answer = QMessageBox.question(self, "Confirm organization", f"Move {len(self.preview_items)} file(s)? Existing destinations will be renamed safely.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        successes = 0
        for item in self.preview_items:
            try:
                moved = safe_move(item["source"], item["destination"], conflict="rename")
                self.database.add_history("Move", item["source"], str(moved), "Success", undo_supported=True)
                successes += 1
            except Exception as exc:
                self.database.add_history("Move", item["source"], item["destination"], "Failed", str(exc), False)
        QMessageBox.information(self, "Organizer", f"Moved {successes} file(s). Failed moves are recorded in History.")
        self.preview()
