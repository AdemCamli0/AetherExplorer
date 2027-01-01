from PySide6.QtCore import QPoint, Qt
from PySide6.QtGui import QPalette
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QTableWidgetItem

from ui.widgets.data_table import DataTable


def test_formatted_sizes_compare_by_numeric_value():
    app = QApplication.instance() or QApplication([])
    table = DataTable(["File", "Size"])
    for display, size in (
        ("1.0 GB", 1024**3),
        ("1.1 GB", int(1.1 * 1024**3)),
        ("1.5 GB", int(1.5 * 1024**3)),
        ("1.0 MB", 1024**2),
    ):
        row = table.rowCount()
        table.insertRow(row)
        table.setItem(row, 0, QTableWidgetItem(display))
        size_item = QTableWidgetItem(display)
        size_item.setData(Qt.ItemDataRole.UserRole, size)
        table.setItem(row, 1, size_item)

    table.resize(500, 240)
    table.show()
    app.processEvents()
    header = table.horizontalHeader()
    click_point = QPoint(
        header.sectionViewportPosition(1) + header.sectionSize(1) // 2,
        header.height() // 2,
    )
    QTest.mouseClick(header.viewport(), Qt.MouseButton.LeftButton, pos=click_point)
    assert [table.item(row, 1).text() for row in range(4)] == ["1.0 MB", "1.0 GB", "1.1 GB", "1.5 GB"]
    QTest.mouseClick(header.viewport(), Qt.MouseButton.LeftButton, pos=click_point)
    assert [table.item(row, 1).text() for row in range(4)] == ["1.5 GB", "1.1 GB", "1.0 GB", "1.0 MB"]
    table.close()


def test_theme_selector_returns_light_stylesheet():
    from app.theme import palette_for_theme, stylesheet_for_theme

    light = stylesheet_for_theme("Light")
    dark = stylesheet_for_theme("Dark")
    assert light != dark
    assert "#f3f6fb" in light
    assert "#0e1623" in dark
    assert "#navButton:!checked" in light
    assert "color: #26374d" in light
    assert "color: #e2e8f0" in dark
    assert palette_for_theme("Light").color(QPalette.ColorRole.Window).name() == "#f3f6fb"
    assert palette_for_theme("Dark").color(QPalette.ColorRole.Window).name() == "#0e1623"


def test_dashboard_summary_updates_application_and_large_file_counts():
    from ui.dashboard import Dashboard
    from app.database import Database
    import tempfile
    from pathlib import Path

    app = QApplication.instance() or QApplication([])
    with tempfile.TemporaryDirectory() as directory:
        database = Database(Path(directory) / "test.db")
        dashboard = Dashboard(database)
        dashboard.set_installed_app_count(42)
        dashboard.set_large_file_count(7)

        assert dashboard.summary_labels["Installed apps"].text() == "42"
        assert dashboard.summary_labels["Large files"].text() == "7"
        dashboard.close()


def test_breadcrumb_uses_clickable_path_segments():
    from ui.widgets.breadcrumb import Breadcrumb

    app = QApplication.instance() or QApplication([])
    breadcrumb = Breadcrumb()
    navigated = []
    breadcrumb.set_path(r"C:\Users\Example", lambda path: navigated.append(path))

    buttons = [
        breadcrumb.layout.itemAt(index).widget()
        for index in range(breadcrumb.layout.count())
        if breadcrumb.layout.itemAt(index).widget()
        and breadcrumb.layout.itemAt(index).widget().objectName() == "breadcrumbButton"
    ]
    assert [button.text() for button in buttons] == ["C:", "Users", "Example"]
    assert [button.toolTip() for button in buttons] == [
        "Navigate to C:\\",
        r"Navigate to C:\Users",
        r"Navigate to C:\Users\Example",
    ]
    buttons[1].click()
    assert navigated == [r"C:\Users"]
    breadcrumb.close()
