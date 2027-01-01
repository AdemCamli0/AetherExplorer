"""Shared application stylesheets."""
from PySide6.QtGui import QColor, QPalette

DARK_STYLE = """
* { font-family: Segoe UI, Arial; font-size: 10pt; }
QMainWindow, QWidget { background: #0e1623; color: #dbe7f5; }
#sidebar { background: #101827; border-right: 1px solid #263244; }
#appTitle { color: #ffffff; font-size: 15pt; font-weight: 700; padding: 2px 0; line-height: 1.25; }
#pageTitle { color: #f8fafc; font-size: 23pt; font-weight: 700; padding: 2px 0 8px 0; }
#sectionTitle { color: #cbd5e1; font-size: 12pt; font-weight: 600; padding: 8px 0 2px 0; }
#navButton { text-align: left; border: 1px solid transparent; border-radius: 9px; padding: 10px 13px; color: #e2e8f0; font-size: 10.5pt; font-weight: 500; }
#navButton:hover { background: #192538; border-color: #26374e; color: #e5eef9; }
#navButton:checked { background: #1a3150; border-color: #3265a0; color: #a7d0ff; font-weight: 600; }
#navButton:focus { border-color: #4c91dc; }
#sidebarSeparator { color: #263244; background: #263244; max-height: 1px; }
#analysisStatus { color: #f1f5f9; background: #17283b; border: 1px solid #31526f; border-radius: 8px; padding: 9px 12px; font-weight: 600; }
#breadcrumbButton { color: #a7d0ff; border: none; border-radius: 4px; padding: 4px 6px; text-decoration: underline; }
#breadcrumbButton:hover { background: #1b2a3d; color: #dbeafe; }
#breadcrumbSeparator { color: #7187a0; padding: 0 2px; }
#muted { color: #a9b8cc; }
#driveCard, #summaryCard { background: #151f2e; border: 1px solid #263244; border-radius: 12px; }
#driveCard { padding: 2px; }
#driveCard:hover { border-color: #3b82f6; background: #182438; }
#cardTitle { color: #f1f5f9; font-weight: 600; }
#summaryValue { color: #60a5fa; font-size: 16pt; font-weight: 700; }
QPushButton { background: #245cb8; border: 1px solid #3675d1; border-radius: 8px; color: #ffffff; padding: 9px 15px; min-height: 20px; }
QPushButton:hover { background: #2f70d0; border-color: #68a2f2; }
QPushButton:pressed { background: #1c4a96; }
QPushButton:disabled { background: #273447; border-color: #344359; color: #8291a6; }
QPushButton:flat { background: transparent; color: #60a5fa; }
QLineEdit, QComboBox, QSpinBox, QListWidget { background: #141f2e; color: #e0e9f5; border: 1px solid #3a4b62; border-radius: 8px; padding: 8px 10px; min-height: 20px; selection-background-color: #285c9f; selection-color: #ffffff; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 24px; margin: 0 6px 0 0; border: none; background: transparent; }
QComboBox::drop-down:hover { background: transparent; }
QComboBox::down-arrow { width: 10px; height: 10px; }
QSpinBox#largeMinimum::up-button, QSpinBox#largeMinimum::down-button { width: 0; height: 0; border: none; background: transparent; }
QSpinBox#largeMinimum { padding-right: 10px; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #3b82f6; }
QListWidget::item { padding: 6px 8px; border-radius: 5px; }
QListWidget::item:hover { background: #202f44; }
QTableWidget { background: #111b29; alternate-background-color: #172334; border: 1px solid #344359; border-radius: 8px; gridline-color: #26364b; selection-background-color: #285c9f; selection-color: #ffffff; }
QTableWidget::item { padding: 5px 8px; }
QHeaderView::section { background: #202e42; color: #e0e9f5; border: none; border-right: 1px solid #344359; padding: 11px 10px; font-weight: 600; }
QHeaderView::section:hover { background: #2b3e58; color: #ffffff; }
QToolTip { background: #17263a; color: #f4f8ff; border: 1px solid #52739e; border-radius: 5px; padding: 6px 8px; }
QScrollArea, QScrollBar { border: none; }
QScrollBar:vertical { background: #101827; width: 11px; margin: 2px; }
QScrollBar::handle:vertical { background: #42536b; min-height: 24px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #5b7290; }
QProgressBar { background: #263244; border-radius: 6px; text-align: center; height: 16px; padding: 1px; }
QProgressBar::chunk { background: #3b82f6; border-radius: 6px; }
"""

LIGHT_STYLE = """
* { font-family: Segoe UI, Arial; font-size: 10pt; }
QMainWindow, QWidget { background: #f3f6fb; color: #172235; }
#sidebar { background: #ffffff; border-right: 1px solid #dbe3ee; }
#appTitle { color: #12213a; font-size: 15pt; font-weight: 700; padding: 2px 0; }
#pageTitle { color: #142238; font-size: 23pt; font-weight: 700; padding: 2px 0 8px 0; }
#sectionTitle { color: #34445c; font-size: 12pt; font-weight: 600; padding: 8px 0 2px 0; }
#navButton { text-align: left; border: 1px solid transparent; border-radius: 9px; padding: 10px 13px; color: #2c405a; font-size: 10.5pt; font-weight: 600; }
#navButton:!checked { background: #ffffff; border-color: transparent; color: #26374d; }
#navButton:hover { background: #f0f5fc; border-color: #e1e9f4; color: #1b2d47; }
#navButton:checked { background: #e5f0ff; border-color: #a9c9ef; color: #0d3d76; font-weight: 700; }
#navButton:focus { border-color: #6b9ed8; }
#sidebarSeparator { color: #dbe3ee; background: #dbe3ee; max-height: 1px; }
#analysisStatus { color: #24354d; background: #eef4fb; border: 1px solid #c9d8e9; border-radius: 8px; padding: 9px 12px; font-weight: 600; }
#breadcrumbButton { color: #246bc1; border: none; border-radius: 4px; padding: 4px 6px; text-decoration: underline; }
#breadcrumbButton:hover { background: #edf4fc; color: #174b89; }
#breadcrumbSeparator { color: #7a8da4; padding: 0 2px; }
#muted { color: #5b6e86; }
#driveCard, #summaryCard { background: #ffffff; border: 1px solid #dce5f0; border-radius: 12px; }
#driveCard { padding: 2px; }
#driveCard:hover { border-color: #70a8ec; background: #f9fbff; }
#cardTitle { color: #1d2b40; font-weight: 600; }
#summaryValue { color: #246bc1; font-size: 16pt; font-weight: 700; }
QPushButton { background: #2462aa; border: 1px solid #1d579b; border-radius: 8px; color: #ffffff; padding: 9px 15px; min-height: 20px; }
QPushButton:hover { background: #1e5596; border-color: #174b89; }
QPushButton:pressed { background: #174780; }
QPushButton:disabled { background: #e4e9f0; border-color: #cbd4df; color: #738197; }
QPushButton:flat { background: transparent; color: #246bc1; }
QLineEdit, QComboBox, QSpinBox, QListWidget { background: #ffffff; color: #172235; border: 1px solid #c4d0df; border-radius: 8px; padding: 8px 10px; min-height: 20px; selection-background-color: #bcd8f8; selection-color: #12213a; }
QComboBox { padding-right: 34px; }
QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: top right; width: 24px; margin: 0 6px 0 0; border: none; background: transparent; }
QComboBox::drop-down:hover { background: transparent; }
QComboBox::down-arrow { width: 10px; height: 10px; }
QSpinBox { padding-right: 30px; }
QSpinBox::up-button, QSpinBox::down-button { subcontrol-origin: border; width: 20px; border: none; background: transparent; }
QSpinBox#largeMinimum::up-button, QSpinBox#largeMinimum::down-button { width: 0; height: 0; border: none; background: transparent; }
QSpinBox#largeMinimum { padding-right: 10px; }
QLineEdit:focus, QComboBox:focus, QSpinBox:focus { border-color: #4c8edb; }
QListWidget::item { padding: 6px 8px; border-radius: 5px; }
QListWidget::item:hover { background: #edf4fc; }
QTableWidget { background: #ffffff; color: #172235; alternate-background-color: #f0f4f9; border: 1px solid #cbd6e4; border-radius: 8px; gridline-color: #dce4ee; selection-background-color: #c4dcf7; selection-color: #12213a; }
QTableWidget::item { padding: 5px 8px; }
QHeaderView::section { background: #e4ebf4; color: #293b53; border: none; border-right: 1px solid #ccd7e4; padding: 11px 10px; font-weight: 600; }
QHeaderView::section:hover { background: #d6e2f0; color: #14263f; }
QToolTip { background: #17263a; color: #f4f8ff; border: 1px solid #52739e; border-radius: 5px; padding: 6px 8px; }
QScrollArea, QScrollBar { border: none; background: transparent; }
QScrollBar:vertical { background: #edf1f6; width: 11px; margin: 2px; }
QScrollBar::handle:vertical { background: #b5c2d2; min-height: 24px; border-radius: 5px; }
QScrollBar::handle:vertical:hover { background: #91a4bc; }
QProgressBar { background: #e1e7ef; color: #172235; border-radius: 6px; text-align: center; height: 16px; padding: 1px; }
QProgressBar::chunk { background: #3474bd; border-radius: 6px; }
QCheckBox { color: #24354d; spacing: 8px; }
"""


def stylesheet_for_theme(theme: str) -> str:
    return LIGHT_STYLE if theme.strip().casefold() == "light" else DARK_STYLE


def palette_for_theme(theme: str) -> QPalette:
    palette = QPalette()
    light = theme.strip().casefold() == "light"
    colors = {
        QPalette.ColorRole.Window: "#f3f6fb" if light else "#0e1623",
        QPalette.ColorRole.WindowText: "#172235" if light else "#dbe7f5",
        QPalette.ColorRole.Base: "#ffffff" if light else "#111b29",
        QPalette.ColorRole.AlternateBase: "#f0f4f9" if light else "#172334",
        QPalette.ColorRole.Text: "#172235" if light else "#dbe7f5",
        QPalette.ColorRole.Button: "#e7edf5" if light else "#202e42",
        QPalette.ColorRole.ButtonText: "#172235" if light else "#e0e9f5",
        QPalette.ColorRole.Highlight: "#c4dcf7" if light else "#285c9f",
        QPalette.ColorRole.HighlightedText: "#12213a" if light else "#ffffff",
        QPalette.ColorRole.Mid: "#e0e8f2" if light else "#263244",
        QPalette.ColorRole.PlaceholderText: "#687991" if light else "#a9b8cc",
    }
    for role, color in colors.items():
        palette.setColor(role, QColor(color))
    return palette
