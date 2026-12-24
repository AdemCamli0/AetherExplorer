from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QPainter, QColor, QPalette
from PySide6.QtWidgets import QApplication, QWidget, QToolTip


class StorageChart(QWidget):
    category_clicked = Signal(str)

    def __init__(self, category_sizes: dict[str, int] | None = None, parent=None):
        super().__init__(parent)
        self.category_sizes = category_sizes or {}
        self._segments: list[tuple[QRectF, str, int, str]] = []
        self._tooltip_text = ""
        self.setMinimumHeight(124)
        self.setMaximumHeight(145)
        self.setMouseTracking(True)

    def set_data(self, data: dict[str, int]) -> None:
        self.category_sizes = data
        self._tooltip_text = ""
        QToolTip.hideText()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = QApplication.palette()
        painter.fillRect(self.rect(), palette.color(QPalette.ColorRole.Window))
        text_color = palette.color(QPalette.ColorRole.Text)
        colors = ["#3b82f6", "#22c55e", "#f59e0b", "#a78bfa", "#ef4444", "#06b6d4", "#ec4899", "#64748b"]
        categories = [(name, int(value)) for name, value in self.category_sizes.items() if value > 0]
        total = sum(value for _, value in categories)
        self._segments = []
        if not total:
            painter.setPen(palette.color(QPalette.ColorRole.PlaceholderText))
            painter.drawText(self.rect(), 0x84, "No scan data available")
            painter.end()
            return
        left = 20
        bar_y = 16
        bar_width = max(100, self.width() - 40)
        offset = 0
        for index, (name, value) in enumerate(categories):
            width = bar_width - offset if index == len(categories) - 1 else int(bar_width * value / total)
            if width <= 0:
                continue
            segment = QRectF(left + offset, bar_y, width, 30)
            painter.fillRect(segment, QColor(colors[index % len(colors)]))
            self._segments.append((segment, name, value, colors[index % len(colors)]))
            offset += width
        legend_y = 66
        col_width = max(125, (self.width() - 40) // 4)
        for index, (name, value) in enumerate(categories):
            col = index % 4
            row = index // 4
            x = 20 + col * col_width
            y = legend_y + row * 24
            painter.fillRect(x, y, 12, 12, QColor(colors[index % len(colors)]))
            painter.setPen(text_color)
            painter.drawText(x + 20, y + 11, f"{name}: {value / (1024**3):.2f} GB")
        painter.end()

    def mouseMoveEvent(self, event) -> None:
        point = event.position()
        for rect, name, value, _ in self._segments:
            if rect.contains(point):
                total = sum(max(0, size) for size in self.category_sizes.values())
                percentage = value / total * 100 if total else 0
                tooltip = f"{name}\n{self._format_size(value)} ({percentage:.1f}%)"
                if tooltip != self._tooltip_text:
                    self._tooltip_text = tooltip
                    QToolTip.showText(event.globalPosition().toPoint(), tooltip, self)
                return
        self._tooltip_text = ""
        QToolTip.hideText()

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            point = event.position()
            for rect, name, _, _ in self._segments:
                if rect.contains(point):
                    self.category_clicked.emit(name)
                    return
        super().mousePressEvent(event)

    def leaveEvent(self, event) -> None:
        self._tooltip_text = ""
        QToolTip.hideText()
        super().leaveEvent(event)

    @staticmethod
    def _format_size(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{value:.1f} {unit}"
            value /= 1024
        return f"{value:.1f} TB"
