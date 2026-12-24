from PySide6.QtCore import QPoint, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from core.scanner import scan_directory
from ui.category_files_dialog import CategoryFilesDialog
from ui.widgets.storage_chart import StorageChart


def test_scan_retains_bounded_file_lists_per_category(tmp_path):
    (tmp_path / "small.jpg").write_bytes(b"x" * 6)
    (tmp_path / "largest.jpg").write_bytes(b"x" * 40)
    (tmp_path / "medium.jpg").write_bytes(b"x" * 20)
    (tmp_path / "notes.txt").write_text("notes")

    result = scan_directory(
        str(tmp_path),
        collect_files=False,
        collect_category_files=True,
        category_file_limit=1,
    )

    assert result.files == []
    assert result.category_file_counts["Images"] == 3
    assert len(result.category_files["Images"]) == 1
    assert result.category_files["Images"][0]["name"] == "largest.jpg"
    assert result.category_file_counts["Documents"] == 1
    assert result.category_files["Documents"][0]["name"] == "notes.txt"


def test_chart_click_emits_category_and_dialog_lists_files(monkeypatch):
    app = QApplication.instance() or QApplication([])
    chart = StorageChart({"Images": 3, "Videos": 1})
    chart.resize(400, 140)
    chart.show()
    app.processEvents()
    emitted = []
    chart.category_clicked.connect(emitted.append)
    segment = chart._segments[0][0]
    point = QPoint(round(segment.center().x()), round(segment.center().y()))
    QTest.mouseClick(chart, Qt.MouseButton.LeftButton, pos=point)
    assert emitted == ["Images"]

    dialog = CategoryFilesDialog("Images", [{
        "name": "photo.jpg",
        "path": "C:/Pictures/photo.jpg",
        "size": 3 * 1024**2,
        "modified": 0,
    }], total_count=1)
    assert dialog.table.rowCount() == 1
    assert dialog.table.item(0, 0).text() == "photo.jpg"
    assert dialog.table.item(0, 1).text() == "3.0 MB"
    dialog.search.setText("absent")
    assert dialog.table.rowCount() == 0
    dialog.close()
    chart.close()
