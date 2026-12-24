from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPainter, QColor, QFont
from PySide6.QtGui import QPalette
from PySide6.QtWidgets import QApplication, QFrame, QVBoxLayout, QLabel, QWidget, QProgressBar


def format_bytes(value: int) -> str:
    units = ["B", "KB", "MB", "GB", "TB"]
    amount = float(value)
    for unit in units:
        if amount < 1024 or unit == units[-1]:
            if unit in ("GB", "TB"):
                return f"{amount:.1f} {unit}"
            return f"{amount:.0f} {unit}"
        amount /= 1024


class DriveCard(QFrame):
    clicked = Signal(str)

    def __init__(self, drive, parent=None):
        super().__init__(parent)
        self.drive = drive
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(150)
        self.setObjectName("driveCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 14, 18, 14)
        title = QLabel(f"{drive.device}  {drive.label or 'Local Disk'}")
        title.setObjectName("cardTitle")
        layout.addWidget(title)
        details = QLabel(f"{format_bytes(drive.used)} used  •  {format_bytes(drive.free)} free")
        details.setObjectName("muted")
        layout.addWidget(details)
        layout.addStretch()
        self.bar = QProgressBar(self)
        self.bar.setRange(0, 100)
        self.bar.setValue(max(0, min(100, int(round(drive.percent)))))
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(8)
        used_color = "#ef4444" if drive.percent >= 90 else "#f59e0b" if drive.percent >= 75 else "#3b82f6"
        track_color = QApplication.palette().color(QPalette.ColorRole.Mid).name()
        self.bar.setStyleSheet(f"QProgressBar{{background:{track_color};border:none;border-radius:4px;}}"
                               f"QProgressBar::chunk{{background:{used_color};border-radius:4px;}}")
        layout.addWidget(self.bar)
        summary = QLabel(f"{drive.percent:.0f}% used  •  {format_bytes(drive.total)} total")
        summary.setObjectName("cardTitle")
        layout.addWidget(summary)
        action = QLabel("Click to analyze drive")
        action.setObjectName("muted")
        action.setAlignment(Qt.AlignmentFlag.AlignRight)
        layout.addWidget(action)
        self.setToolTip(f"Open and analyze {drive.device} ({drive.label or 'Local Disk'})")

    def mouseReleaseEvent(self, event):
        self.clicked.emit(self.drive.mountpoint)
        super().mouseReleaseEvent(event)
