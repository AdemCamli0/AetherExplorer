from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app.theme import DARK_STYLE, LIGHT_STYLE
from ui.large_files_page import LargeFilesPage
from ui.organizer_page import PreviewTooltip


def test_theme_combo_and_large_minimum_styles():
    for style in (DARK_STYLE, LIGHT_STYLE):
        assert "QComboBox::drop-down" in style
        assert "border: none; background: transparent;" in style
        assert "QSpinBox#largeMinimum::up-button" in style
        assert "width: 0; height: 0;" in style


def test_preview_tooltip_uses_dark_high_contrast_style():
    app = QApplication.instance() or QApplication([])
    tooltip = PreviewTooltip()
    assert "#17263a" in tooltip.styleSheet()
    assert "#f4f8ff" in tooltip.styleSheet()
    assert tooltip.label.textFormat() == Qt.TextFormat.PlainText
    tooltip.close()


def test_large_minimum_spin_has_scoped_object_name():
    app = QApplication.instance() or QApplication([])

    class DB:
        def get_setting(self, *args):
            return "100"

    page = LargeFilesPage(DB())
    assert page.minimum.objectName() == "largeMinimum"
    page.close()
