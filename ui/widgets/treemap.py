from PySide6.QtCore import Qt, QPointF, QRectF, Signal
from PySide6.QtGui import QPainter, QColor, QPen, QPalette
from PySide6.QtWidgets import QApplication, QWidget, QToolTip


class Treemap(QWidget):
    selected = Signal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.items = []
        self.rects = []
        self._tooltip_text = ""
        self.setMinimumHeight(160)
        self.setMaximumHeight(190)
        self.setMouseTracking(True)

    def set_items(self, items: list[dict]) -> None:
        self.items = sorted(items, key=lambda item: item.get("size", 0), reverse=True)[:50]
        self.rects = []
        self._tooltip_text = ""
        QToolTip.hideText()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        palette = QApplication.palette()
        painter.fillRect(self.rect(), palette.color(QPalette.ColorRole.Window))
        if not self.items:
            painter.setPen(palette.color(QPalette.ColorRole.PlaceholderText))
            painter.drawText(self.rect(), 0x84, "No items to display")
            painter.end()
            return
        total = sum(item.get("size", 0) for item in self.items) or 1
        rect = self.rect().adjusted(8, 8, -8, -8)
        colors = ["#3b82f6", "#22c55e", "#f59e0b", "#a78bfa", "#ef4444", "#06b6d4", "#ec4899"]
        x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
        remaining = w
        self.rects = []
        for index, item in enumerate(self.items):
            proportion = item.get("size", 0) / total
            item_w = max(2, int(w * proportion)) if index < len(self.items) - 1 else remaining
            item_w = min(item_w, remaining)
            item_rect = QRectF(x, y, item_w, h)
            painter.fillRect(item_rect, QColor(colors[index % len(colors)]))
            painter.setPen(QPen(palette.color(QPalette.ColorRole.Window), 2))
            painter.drawRect(item_rect)
            if item_w > 75:
                painter.setPen(QColor("#ffffff"))
                painter.drawText(item_rect.adjusted(8, 8, -8, -8), 0x21 | 0x800, str(item.get("name", "")))
            self.rects.append((item_rect, item))
            x += item_w
            remaining -= item_w
            if remaining <= 0:
                break
        painter.end()

    def mouseReleaseEvent(self, event):
        for rect, item in self.rects:
            if rect.contains(event.position().x(), event.position().y()):
                self.selected.emit(item)
                break

    def mouseMoveEvent(self, event):
        point = event.position()
        for rect, item in self.rects:
            if rect.contains(point.x(), point.y()):
                size = self._format_size(int(item.get("size", 0)))
                item_type = item.get("type") or item.get("extension") or "Folder"
                tooltip = (
                    f"{item.get('name', 'Unknown')}\n"
                    f"Path: {item.get('path', 'Unknown')}\n"
                    f"Size: {size}\nType: {item_type}"
                )
                if tooltip != self._tooltip_text:
                    self._tooltip_text = tooltip
                    QToolTip.showText(event.globalPosition().toPoint(), tooltip, self)
                return
        self._tooltip_text = ""
        QToolTip.hideText()

    def leaveEvent(self, event):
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
