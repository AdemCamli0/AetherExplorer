from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, QFrame

from app.config import APP_VERSION
from app.icon import create_app_icon


class Sidebar(QWidget):
    page_selected = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(238)
        self.setObjectName("sidebar")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 20, 14, 16)
        layout.setSpacing(6)

        brand = QHBoxLayout()
        brand.setContentsMargins(4, 0, 4, 0)
        brand.setSpacing(11)
        logo = QLabel()
        logo.setPixmap(create_app_icon().pixmap(38, 38))
        brand.addWidget(logo, 0, Qt.AlignmentFlag.AlignTop)
        title = QLabel("Aether\nExplorer")
        title.setObjectName("appTitle")
        brand.addWidget(title, 1)
        layout.addLayout(brand)
        layout.addSpacing(24)

        items = [
            ("Dashboard", "⌂"), ("Drives", "▤"), ("Applications", "▦"),
            ("Large Files", "◫"), ("Organizer", "↗"), ("History", "◷"),
            ("Settings", "⚙"),
        ]
        detailed_tooltips = {
            "Organizer": (
                "File Organizer: choose a source folder and destination, preview proposed "
                "category folders and file moves, then confirm the organization. Existing "
                "destination files are renamed safely instead of overwritten."
            )
        }
        self.buttons = {}
        for name, icon in items:
            button = QPushButton(f"{icon}     {name}")
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.setMinimumHeight(43)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setToolTip(detailed_tooltips.get(name, f"Open the {name.lower()} page."))
            button.clicked.connect(lambda checked=False, n=name: self.page_selected.emit(n))
            layout.addWidget(button)
            self.buttons[name] = button
        layout.addStretch()
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setFrameShadow(QFrame.Shadow.Plain)
        separator.setObjectName("sidebarSeparator")
        layout.addWidget(separator)
        version = QLabel(f"AETHER EXPLORER   •   v{APP_VERSION}")
        version.setAlignment(Qt.AlignmentFlag.AlignLeft)
        version.setObjectName("muted")
        version.setContentsMargins(6, 8, 0, 0)
        layout.addWidget(version)

    def select(self, name: str) -> None:
        for button_name, button in self.buttons.items():
            button.setChecked(button_name == name)
