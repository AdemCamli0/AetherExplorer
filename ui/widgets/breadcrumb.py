from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel


class Breadcrumb(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(4)

    def set_path(self, path: str, callback) -> None:
        while self.layout.count():
            item = self.layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        normalized = path.replace("/", "\\").strip("\\")
        parts = [part for part in normalized.split("\\") if part]
        current = ""
        for index, part in enumerate(parts):
            if index == 0:
                current = part + ("\\" if len(part) == 2 and part[1] == ":" else "")
            else:
                current = current.rstrip("\\") + "\\" + part
            button = QPushButton(part)
            button.setFlat(True)
            button.setObjectName("breadcrumbButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setToolTip(f"Navigate to {current}")
            button.clicked.connect(lambda checked=False, p=current: callback(p))
            self.layout.addWidget(button)
            if index < len(parts) - 1:
                separator = QLabel("›")
                separator.setObjectName("breadcrumbSeparator")
                separator.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.layout.addWidget(separator)
        self.layout.addStretch()
