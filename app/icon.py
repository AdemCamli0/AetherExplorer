"""Aether Explorer application and taskbar icon."""
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPen, QPixmap


def create_app_icon() -> QIcon:
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        unit = size / 64
        painter.scale(unit, unit)

        background = QPainterPath()
        background.addRoundedRect(2, 2, 60, 60, 16, 16)
        painter.fillPath(background, QColor("#101c30"))
        painter.setPen(QPen(QColor("#344b70"), 1.5))
        painter.drawPath(background)

        painter.setPen(QPen(QColor("#56a8ff"), 4.2, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawLine(18, 48, 31, 17)
        painter.setPen(QPen(QColor("#e8f3ff"), 4.2, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        painter.drawLine(31, 17, 47, 48)
        painter.setPen(QPen(QColor("#77d4ff"), 3.6, Qt.PenStyle.SolidLine,
                            Qt.PenCapStyle.RoundCap))
        painter.drawLine(24, 37, 40, 37)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#7de0d2"))
        painter.drawEllipse(39, 13, 8, 8)
        painter.end()
        icon.addPixmap(pixmap)
    return icon
