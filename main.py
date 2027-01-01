"""Aether Explorer desktop application entry point."""
from __future__ import annotations

import os
import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QProgressBar, QMessageBox,
)

from app.config import APP_NAME, DB_PATH
from app.database import Database
from app.icon import create_app_icon
from app.theme import DARK_STYLE, palette_for_theme, stylesheet_for_theme
from ui.main_window import MainWindow


class StartupSplash(QWidget):
    def __init__(self):
        super().__init__(None, Qt.WindowType.SplashScreen | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("startupSplash")
        self.setFixedSize(460, 250)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(32, 28, 32, 26)
        layout.setSpacing(12)
        brand = QLabel("◈  AETHER EXPLORER")
        brand.setStyleSheet("color:#60a5fa;font-size:11pt;font-weight:700;")
        layout.addWidget(brand)
        title = QLabel("Make room for what matters.")
        title.setStyleSheet("color:#f8fafc;font-size:20pt;font-weight:700;")
        layout.addWidget(title)
        description = QLabel("Preparing your storage workspace")
        description.setStyleSheet("color:#94a3b8;font-size:10pt;")
        layout.addWidget(description)
        layout.addStretch()
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        layout.addWidget(self.progress)
        self.status = QLabel("Starting application…")
        self.status.setStyleSheet("color:#94a3b8;font-size:9pt;")
        layout.addWidget(self.status)
        self.setStyleSheet(
            "#startupSplash{background:#101827;border:1px solid #263244;border-radius:16px;}"
            "QProgressBar{background:#263244;border:0;border-radius:3px;}"
            "QProgressBar::chunk{background:#3b82f6;border-radius:3px;}"
        )


def main() -> int:
    if os.name == "nt":
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("Aether.Explorer.Desktop")
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setStyle("Fusion")
    app.setStyleSheet(DARK_STYLE)
    app.setPalette(palette_for_theme("Dark"))
    app.setWindowIcon(create_app_icon())
    splash = StartupSplash()
    screen = app.primaryScreen()
    if screen:
        splash.move(screen.availableGeometry().center() - splash.rect().center())
    splash.show()
    state: dict[str, MainWindow | None] = {"window": None}

    def initialize() -> None:
        splash.status.setText("Loading settings and building your workspace…")
        try:
            database = Database(DB_PATH)
            theme = database.get_setting("theme", "Dark")
            app.setStyleSheet(stylesheet_for_theme(theme))
            app.setPalette(palette_for_theme(theme))
            window = MainWindow(database)
            state["window"] = window
            window.show()
            window.start_drive_discovery()
            splash.close()
        except Exception as exc:
            splash.close()
            QMessageBox.critical(None, "Startup failed", f"{APP_NAME} could not start:\n{exc}")
            app.quit()

    QTimer.singleShot(450, initialize)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
