from PySide6.QtCore import Signal
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QFormLayout, QComboBox, QLineEdit,
                               QSpinBox, QCheckBox, QPushButton, QLabel, QMessageBox)
from app.config import APP_VERSION, CACHE_DIR
from core.cache_manager import clear_cache


class SettingsPage(QWidget):
    theme_changed = Signal(str)

    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.database = database
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("Settings")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        form = QFormLayout()
        self.theme = QComboBox()
        self.theme.addItems(["Dark", "Light"])
        self.theme.setToolTip("Choose the color palette for the whole application.")
        self.theme.setCurrentText(database.get_setting("theme", "Dark"))
        form.addRow("Theme", self.theme)
        self.startup = QComboBox()
        self.startup.addItems(["Dashboard", "Drives", "Applications", "Large Files", "Organizer", "History", "Settings"])
        self.startup.setToolTip("Choose which section is selected after the application opens.")
        self.startup.setCurrentText(database.get_setting("startup_page", "Dashboard"))
        form.addRow("Startup page", self.startup)
        self.exclusions = QLineEdit(database.get_setting("default_exclusions", ""))
        self.exclusions.setToolTip("Comma-separated folder names or path fragments omitted from scans.")
        form.addRow("Scan exclusions", self.exclusions)
        self.minimum = QSpinBox()
        self.minimum.setRange(1, 100000)
        self.minimum.setValue(int(database.get_setting("minimum_large_size_mb", "100")))
        form.addRow("Minimum large-file size (MB)", self.minimum)
        self.cache = QCheckBox("Enable scan cache")
        self.cache.setChecked(database.get_setting("scan_cache_enabled", "True") == "True")
        form.addRow("Cache", self.cache)
        self.refresh = QCheckBox("Automatic refresh")
        self.refresh.setChecked(database.get_setting("automatic_refresh", "False") == "True")
        form.addRow("Refresh", self.refresh)
        layout.addLayout(form)
        save = QPushButton("Save settings")
        save.setToolTip("Save preferences and apply the selected theme.")
        save.clicked.connect(self.save)
        layout.addWidget(save)
        clear = QPushButton("Clear scan cache")
        clear.setToolTip("Remove cached scan data. This does not delete personal files.")
        clear.clicked.connect(self.clear_cache)
        layout.addWidget(clear)
        layout.addWidget(QLabel(f"Application version: {APP_VERSION}"))
        layout.addStretch()

    def save(self) -> None:
        self.database.set_setting("theme", self.theme.currentText())
        self.database.set_setting("startup_page", self.startup.currentText())
        self.database.set_setting("default_exclusions", self.exclusions.text())
        self.database.set_setting("minimum_large_size_mb", str(self.minimum.value()))
        self.database.set_setting("scan_cache_enabled", str(self.cache.isChecked()))
        self.database.set_setting("automatic_refresh", str(self.refresh.isChecked()))
        self.theme_changed.emit(self.theme.currentText())
        QMessageBox.information(self, "Settings", "Settings saved.")

    def clear_cache(self) -> None:
        count = clear_cache(CACHE_DIR)
        QMessageBox.information(self, "Scan cache", f"Removed {count} cached file(s).")
