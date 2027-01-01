from PySide6.QtCore import QEvent, QPointF, Qt
from PySide6.QtGui import QMouseEvent
from PySide6.QtWidgets import QApplication, QToolTip

from ui.widgets.storage_chart import StorageChart
from ui.widgets.treemap import Treemap


def _mouse_move(x: float, y: float) -> QMouseEvent:
    position = QPointF(x, y)
    return QMouseEvent(
        QEvent.Type.MouseMove,
        position,
        position,
        Qt.MouseButton.NoButton,
        Qt.MouseButton.NoButton,
        Qt.KeyboardModifier.NoModifier,
    )


def test_storage_chart_is_compact_and_shows_category_size(monkeypatch):
    app = QApplication.instance() or QApplication([])
    tooltips = []
    monkeypatch.setattr(QToolTip, "showText", lambda point, text, *args: tooltips.append(text))
    chart = StorageChart({"Images": 3 * 1024**3, "Videos": 1024**3})
    chart.resize(600, 140)
    chart.show()
    app.processEvents()

    assert chart.height() <= 145
    rect = chart._segments[0][0]
    chart.mouseMoveEvent(_mouse_move(rect.center().x(), rect.center().y()))

    assert tooltips and "Images" in tooltips[-1] and "3.0 GB" in tooltips[-1]
    chart.close()


def test_treemap_is_compact_and_shows_item_details(monkeypatch):
    app = QApplication.instance() or QApplication([])
    tooltips = []
    monkeypatch.setattr(QToolTip, "showText", lambda point, text, *args: tooltips.append(text))
    chart = Treemap()
    chart.set_items([{
        "name": "video.mp4",
        "path": "C:/Media/video.mp4",
        "size": 2 * 1024**3,
        "extension": ".mp4",
    }])
    chart.resize(600, 180)
    chart.show()
    app.processEvents()

    assert chart.height() <= 190
    rect = chart.rects[0][0]
    chart.mouseMoveEvent(_mouse_move(rect.center().x(), rect.center().y()))

    assert tooltips and "video.mp4" in tooltips[-1]
    assert "2.0 GB" in tooltips[-1] and ".mp4" in tooltips[-1]
    chart.close()
