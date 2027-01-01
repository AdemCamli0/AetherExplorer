from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGridLayout
from ui.widgets.drive_card import DriveCard


class DrivesPage(QWidget):
    drive_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("Drives")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        hint = QLabel("Select a drive card to open its folders and analyze disk usage.")
        hint.setObjectName("muted")
        layout.addWidget(hint)
        self.grid = QGridLayout()
        layout.addLayout(self.grid)
        self.status = QLabel("Discovering drives…")
        self.status.setObjectName("muted")
        layout.addWidget(self.status)
        layout.addStretch()

    def set_drives(self, drives) -> None:
        while self.grid.count():
            item = self.grid.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.status.setText("" if drives else "No accessible drives found.")
        for index, drive in enumerate(drives):
            card = DriveCard(drive)
            card.clicked.connect(self.drive_selected.emit)
            self.grid.addWidget(card, index // 3, index % 3)
