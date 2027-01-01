"""Generate representative README screenshots with synthetic demo data."""
from __future__ import annotations

import os
import sys
import tempfile
from datetime import datetime
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import QApplication

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.database import Database
from app.theme import palette_for_theme, stylesheet_for_theme
from core.drive_manager import DriveInfo
from ui.main_window import MainWindow


def save_window(window: MainWindow, output: Path) -> None:
    window.repaint()
    QApplication.processEvents()
    window.grab().save(str(output))


def main() -> None:
    app = QApplication.instance() or QApplication([])
    app.setStyle("Fusion")
    font_files = [
        r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf",
        r"C:\Windows\Fonts\seguisym.ttf",
        r"C:\Windows\Fonts\seguiemj.ttf",
    ]
    for font_file in font_files:
        if Path(font_file).exists():
            QFontDatabase.addApplicationFont(font_file)
    app.setFont(QFont("Segoe UI", 10))

    with tempfile.TemporaryDirectory() as temp_dir:
        database = Database(Path(temp_dir) / "screenshots.db")
        database.set_setting("theme", "Dark")
        app.setStyleSheet(stylesheet_for_theme("Dark"))
        app.setPalette(palette_for_theme("Dark"))

        window = MainWindow(database)
        window.resize(1250, 800)
        window.show()
        QApplication.processEvents()

        drives = [
            DriveInfo("C:", "C:\\", "NTFS", 512 * 1024**3, 318 * 1024**3,
                      194 * 1024**3, 62.1, "System"),
            DriveInfo("D:", "D:\\", "NTFS", 2 * 1024**4, 734 * 1024**3,
                      1316 * 1024**3, 35.8, "Data"),
        ]

        window.dashboard.set_drives(drives)
        window.dashboard.summary_labels["Scanned files"].setText("486,342")
        window.dashboard.summary_labels["Scanned storage"].setText("318.0 GB")
        window.dashboard.summary_labels["Installed apps"].setText("82")
        window.dashboard.summary_labels["Large files"].setText("1,246")
        window.dashboard.summary_labels["Last scan"].setText("Demo")
        window.dashboard.chart.set_data({
            "Documents": 56 * 1024**3,
            "Images": 88 * 1024**3,
            "Videos": 121 * 1024**3,
            "Development Files": 24 * 1024**3,
            "Archives": 19 * 1024**3,
            "Other": 10 * 1024**3,
        })

        output = ROOT / "docs" / "screenshots"
        output.mkdir(parents=True, exist_ok=True)

        window.select_page("Dashboard")
        save_window(window, output / "dashboard-dark.png")

        window.select_page("Drives")
        window.drives.set_drives(drives)
        save_window(window, output / "drives-dark.png")

        window.select_page("Applications")

        window.applications.apps = [
            {"name": "Visual Studio Code", "publisher": "Microsoft", "version": "1.107",
             "size": 412 * 1024**2, "size_type": "Calculated", "install_location": r"C:\Example\VS Code"},
            {"name": "Google Chrome", "publisher": "Google", "version": "143.0",
             "size": 288 * 1024**2, "size_type": "Calculated", "install_location": r"C:\Example\Chrome"},
            {"name": "Git", "publisher": "The Git Project", "version": "2.52",
             "size": 96 * 1024**2, "size_type": "Calculated", "install_location": r"C:\Example\Git"},
        ]
        window.applications.filter_rows()
        save_window(window, output / "applications-dark.png")

        window.select_page("Large Files")
        window.large_files.set_drives(drives)
        window.large_files.results = [
            {"name": "Windows11.iso", "size": 6 * 1024**3,
             "disk_size": 6 * 1024**3, "extension": ".iso", "path": r"C:\Downloads\Windows11.iso",
             "modified": datetime(2027, 1, 1, 15, 42).timestamp(),
             "system_type": "User", "system_reason": "Not marked as a Windows system/protected file."},
            {"name": "pagefile.sys", "size": 80 * 1024**3,
             "disk_size": 6 * 1024**3, "extension": ".sys", "path": r"C:\pagefile.sys",
             "modified": datetime(2027, 1, 1, 14, 15).timestamp(),
             "system_type": "System", "system_reason": "Windows paging or hibernation file."},
            {"name": "Visual Studio Code Setup.exe", "size": 148 * 1024**2,
             "disk_size": 146 * 1024**2, "extension": ".exe", "path": r"C:\Downloads\Visual Studio Code Setup.exe",
             "modified": datetime(2026, 12, 28, 11, 8).timestamp(),
             "system_type": "User", "system_reason": "Not marked as a Windows system/protected file."},
        ]
        window.large_files.table.setRowCount(0)
        window.large_files._append_rows(window.large_files.results)
        window.large_files.table.sort_by_column(1, Qt.SortOrder.DescendingOrder)
        save_window(window, output / "large-files-dark.png")

        organizer_source = Path(temp_dir) / "organizer-source"
        organizer_source.mkdir()
        (organizer_source / "photo.jpg").write_bytes(b"image")
        (organizer_source / "report.pdf").write_bytes(b"pdf")
        (organizer_source / "README").write_text("no extension")
        (organizer_source / "archive.zip").write_bytes(b"zip")
        (organizer_source / "source.py").write_text("print('demo')")
        window.select_page("Organizer")
        window.organizer.source.setText(str(organizer_source))
        window.organizer.sort_mode.setCurrentText("Smart auto")
        window.organizer.preview()
        save_window(window, output / "organizer-dark.png")

        window.apply_theme("Light")
        window.select_page("Settings")
        save_window(window, output / "settings-light.png")

        window.close()


if __name__ == "__main__":
    main()
