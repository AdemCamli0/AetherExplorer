from pathlib import Path
import json
import shutil
import tempfile
from PySide6.QtCore import QRect, QSize, Qt, QEvent, QPoint
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
                               QPushButton, QFileDialog, QFrame, QScrollArea,
                               QLayout, QSizePolicy, QMessageBox, QGroupBox,
                               QComboBox, QSpinBox, QTableWidget, QTableWidgetItem,
                               QCheckBox, QAbstractItemView, QHeaderView)
from core.file_organizer import build_preview
from core.scanner import categorize_extension
from core.file_operations import safe_move
from app.database import Database


class FlowLayout(QLayout):
    def __init__(self, margin=0, spacing=-1):
        super().__init__()
        self._items = []
        self._spacing = spacing
        self.setContentsMargins(margin, margin, margin, margin)

    def addItem(self, item) -> None:
        self._items.append(item)

    def count(self) -> int:
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        if 0 <= index < len(self._items):
            return self._items.pop(index)
        return None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        return self._do_layout(width, False)

    def setGeometry(self, rect) -> None:
        super().setGeometry(rect)
        self._do_layout(rect.width(), True)

    def sizeHint(self):
        return QSize(400, 300)

    def minimumSize(self):
        return QSize(0, 0)

    def _do_layout(self, width: int, apply_positions: bool) -> int:
        margins = self.contentsMargins()
        available = max(0, width - margins.left() - margins.right())
        x = margins.left()
        y = margins.top()
        line_height = 0
        spacing = self._spacing if self._spacing >= 0 else self.spacing()
        for item in self._items:
            hint = item.sizeHint()
            next_x = x + hint.width() + spacing
            if x > margins.left() and next_x > available + margins.left():
                x = margins.left()
                y += line_height + spacing
                line_height = 0
            if apply_positions:
                item.setGeometry(QRect(x, y, hint.width(), hint.height()))
            x += hint.width() + spacing
            line_height = max(line_height, hint.height())
        return y + line_height + margins.bottom()


class PreviewTooltip(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
        self.setObjectName("previewTooltip")
        self.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setMaximumWidth(560)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 8, 10, 8)
        self.label = QLabel()
        self.label.setWordWrap(True)
        self.label.setTextFormat(Qt.TextFormat.PlainText)
        self.label.setObjectName("previewTooltipText")
        layout.addWidget(self.label)
        self.setStyleSheet(
            "#previewTooltip { background:#17263a; border:1px solid #52739e; "
            "border-radius:6px; }"
            "#previewTooltipText { background:transparent; color:#f4f8ff; "
            "font-size:10pt; padding:2px; }"
        )
        self._texts = {}

    def attach(self, widget, text: str) -> None:
        self._texts[widget] = text
        widget.installEventFilter(self)

    def eventFilter(self, watched, event) -> bool:
        if watched not in self._texts:
            return False
        if event.type() == QEvent.Type.Enter:
            self.label.setText(self._texts[watched])
            self.adjustSize()
            self.move(QCursor.pos() + QPoint(12, 12))
            self.show()
        elif event.type() in (QEvent.Type.Leave, QEvent.Type.Hide):
            self.hide()
        elif event.type() == QEvent.Type.MouseMove and self.isVisible():
            self.move(QCursor.pos() + QPoint(12, 12))
        return False


class OrganizerPage(QWidget):
    def __init__(self, database: Database, parent=None):
        super().__init__(parent)
        self.database = database
        self.custom_rules = self._load_rules()
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        layout = QVBoxLayout(body)
        layout.setContentsMargins(24, 20, 24, 20)
        title = QLabel("File Organizer")
        title.setObjectName("pageTitle")
        layout.addWidget(title)
        description = QLabel(
            "Choose a source folder and organization mode, preview the proposed folders "
            "and file moves, then confirm. Files are organized directly inside the source folder."
        )
        description.setObjectName("muted")
        description.setWordWrap(True)
        description.setToolTip(
            "Organizer runs custom rules first, then predefined extension categories. "
            "Preview shows every proposed file and organized folder before any move. "
            "Confirming moves files only after your explicit approval; conflicts are "
            "handled by safe renaming and successful moves are recorded in History."
        )
        layout.addWidget(description)
        source_row = QHBoxLayout()
        source_row.addWidget(QLabel("Source"))
        self.source = QLineEdit()
        source_row.addWidget(self.source)
        choose_source = QPushButton("Browse")
        choose_source.setToolTip("Choose the folder whose files should be included in the preview.")
        choose_source.clicked.connect(self.choose_source)
        source_row.addWidget(choose_source)
        layout.addLayout(source_row)
        sort_row = QHBoxLayout()
        sort_row.addWidget(QLabel("Organization mode"))
        self.sort_mode = QComboBox()
        self.sort_mode.addItems([
            "Smart auto",
            "By type",
            "By size",
            "By name",
            "By creation date/time",
            "Move all to root",
        ])
        self.sort_mode.setToolTip(
            "Smart auto: type folders, No Extension folder, then date/time subfolders. "
            "By type: predefined extension categories. By size: size ranges. "
            "By name: first-letter ranges. By creation date/time: year/month/day folders. "
            "Move all to root: recursively move every file directly into the source root."
        )
        sort_row.addWidget(self.sort_mode)
        sort_row.addStretch()
        layout.addLayout(sort_row)
        self.sort_mode.setCurrentText("Smart auto")
        preview_button = QPushButton("Preview organization")
        preview_button.setToolTip(
            "Build a complete preview of organized folders, original files, target paths "
            "and conflicts. Preview is read-only and does not move anything."
        )
        preview_button.clicked.connect(self.preview)
        layout.addWidget(preview_button)
        self.preview_summary = QLabel("Preview not created.")
        self.preview_summary.setObjectName("muted")
        layout.addWidget(self.preview_summary)
        self.preview_scroll = QScrollArea()
        self.preview_scroll.setWidgetResizable(True)
        self.preview_scroll.setMinimumHeight(330)
        self.preview_body = QWidget()
        self.preview_flow = FlowLayout(8, 12)
        self.preview_body.setLayout(self.preview_flow)
        self.preview_scroll.setWidget(self.preview_body)
        layout.addWidget(self.preview_scroll, 1)
        apply_button = QPushButton("Confirm and organize")
        apply_button.setToolTip("Move the files shown in the preview. Existing files are renamed safely.")
        apply_button.clicked.connect(self.apply)
        layout.addWidget(apply_button)
        self.preview_items = []
        self._category_cards = []
        self.preview_tooltip = PreviewTooltip(self)
        scroll.setWidget(body)
        root_layout.addWidget(scroll)

    def choose_source(self) -> None:
        path = QFileDialog.getExistingDirectory(self, "Select source directory")
        if path:
            self.source.setText(path)

    def preview(self) -> None:
        source = self.source.text()
        self.preview_items = build_preview(
            source,
            source,
            organization_mode=self._organization_mode(),
        )
        self._clear_layout(self.preview_flow)
        self._category_cards = []
        categories = {}
        for item in self.preview_items:
            categories.setdefault(item["category"], []).append(item)
        for category, items in categories.items():
            card = self._build_category_card(category, items)
            self.preview_flow.addWidget(card)
            self._category_cards.append(card)
        conflict_count = sum("renamed" in item["conflict"] for item in self.preview_items)
        self.preview_summary.setText(
            f"{len(self.preview_items):,} files • {len(categories):,} organized folders • "
            f"{conflict_count:,} conflicts will use safe renaming"
        )
        if not self.preview_items:
            QMessageBox.information(self, "Preview", "No files were found or the source folder is invalid.")

    def _build_rule_controls(self, layout) -> None:
        group = QGroupBox("Custom organization rules")
        group.setToolTip(
            "Custom rules run before predefined extension categories. "
            "The first matching rule wins. Use a destination folder name relative to the destination base."
        )
        group_layout = QVBoxLayout(group)
        top = QHBoxLayout()
        self.rule_name = QLineEdit()
        self.rule_name.setPlaceholderText("Rule name")
        top.addWidget(self.rule_name)
        self.rule_match = QComboBox()
        self.rule_match.addItems(["Extension", "File name", "Size", "Modified date"])
        top.addWidget(self.rule_match)
        self.rule_operator = QComboBox()
        top.addWidget(self.rule_operator)
        self.rule_operator.currentTextChanged.connect(self._update_rule_value_state)
        self.rule_value = QLineEdit()
        self.rule_value.setPlaceholderText("Value")
        top.addWidget(self.rule_value)
        self.rule_unit = QComboBox()
        self.rule_unit.addItems(["B", "KB", "MB", "GB"])
        self.rule_unit.setVisible(False)
        top.addWidget(self.rule_unit)
        self.rule_destination = QLineEdit()
        self.rule_destination.setPlaceholderText("Destination folder")
        top.addWidget(self.rule_destination)
        add = QPushButton("Add rule")
        add.setToolTip("Add a custom rule. It will run before predefined extension categories.")
        add.clicked.connect(self._add_rule)
        top.addWidget(add)
        group_layout.addLayout(top)
        self.rule_table = QTableWidget(0, 8)
        self.rule_table.setHorizontalHeaderLabels([
            "Order", "Rule", "Match", "Operator", "Value", "Destination", "Enabled", "Delete"
        ])
        self.rule_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.rule_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.rule_table.verticalHeader().setVisible(False)
        self.rule_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.rule_table.horizontalHeader().setStretchLastSection(True)
        self.rule_table.setMaximumHeight(190)
        group_layout.addWidget(self.rule_table)
        rule_actions = QHBoxLayout()
        move_up = QPushButton("Move up")
        move_up.clicked.connect(lambda: self._move_rule(-1))
        move_down = QPushButton("Move down")
        move_down.clicked.connect(lambda: self._move_rule(1))
        rule_actions.addWidget(move_up)
        rule_actions.addWidget(move_down)
        rule_actions.addStretch()
        group_layout.addLayout(rule_actions)
        layout.addWidget(group)
        self.rule_match.currentTextChanged.connect(self._update_rule_operators)
        self._update_rule_operators("Extension")

    def _update_rule_operators(self, match: str) -> None:
        options = {
            "Extension": ["Equals", "Contains", "Starts with", "Ends with", "No extension"],
            "File name": ["Contains", "Equals", "Starts with", "Ends with"],
            "Size": ["Greater than", "Greater or equal", "Less than", "Less or equal", "Equals"],
            "Modified date": ["After", "On or after", "Before", "On or before", "On date"],
        }
        self.rule_operator.clear()
        self.rule_operator.addItems(options.get(match, []))
        self.rule_unit.setVisible(match == "Size")
        self._update_rule_value_state(self.rule_operator.currentText())
        self.rule_value.setPlaceholderText(
            "YYYY-MM-DD" if match == "Modified date"
            else "Number" if match == "Size"
            else "Value"
        )

    def _update_rule_value_state(self, operator: str) -> None:
        self.rule_value.setEnabled(operator != "No extension")

    def _add_rule(self) -> None:
        match = self.rule_match.currentText()
        operator = self.rule_operator.currentText()
        destination = self.rule_destination.text().strip()
        value = self.rule_value.text().strip()
        if not destination:
            QMessageBox.warning(self, "Organizer", "Enter a destination folder for the rule.")
            return
        destination_path = Path(destination)
        if destination_path.is_absolute() or ".." in destination_path.parts:
            QMessageBox.warning(
                self,
                "Organizer",
                "Destination folder must be a relative folder name inside the destination base.",
            )
            return
        if operator != "No extension" and not value:
            QMessageBox.warning(self, "Organizer", "Enter a rule value.")
            return
        if match == "Size":
            try:
                float(value)
            except ValueError:
                QMessageBox.warning(self, "Organizer", "Size rule value must be a number.")
                return
        if match == "Modified date":
            try:
                datetime.fromisoformat(value)
            except ValueError:
                QMessageBox.warning(self, "Organizer", "Modified date must use YYYY-MM-DD.")
                return
        match_key = {"Extension": "extension", "File name": "name", "Size": "size",
                     "Modified date": "modified"}[match]
        operator_key = {
            "Equals": "equals", "Contains": "contains", "Starts with": "starts_with",
            "Ends with": "ends_with", "No extension": "no_extension",
            "Greater than": "greater_than", "Greater or equal": "greater_or_equal",
            "Less than": "less_than", "Less or equal": "less_or_equal",
            "After": "after", "On or after": "on_or_after", "Before": "before",
            "On or before": "on_or_before", "On date": "on_date",
        }[operator]
        rule = {
            "name": self.rule_name.text().strip() or f"{match} rule",
            "match": match_key,
            "operator": operator_key,
            "value": value,
            "unit": self.rule_unit.currentText() if match == "Size" else "",
            "destination": destination,
            "enabled": True,
        }
        self.custom_rules.append(rule)
        self._save_rules()
        self._render_rules()
        self.rule_name.clear()
        self.rule_value.clear()
        self.rule_destination.clear()

    def _load_rules(self) -> list[dict]:
        try:
            rules = json.loads(self.database.get_setting("organizer_rules", "[]"))
            return rules if isinstance(rules, list) else []
        except (json.JSONDecodeError, TypeError):
            return []

    def _save_rules(self) -> None:
        self.database.set_setting("organizer_rules", json.dumps(self.custom_rules))

    def _render_rules(self) -> None:
        self.rule_table.setRowCount(0)
        for index, rule in enumerate(self.custom_rules):
            row = self.rule_table.rowCount()
            self.rule_table.insertRow(row)
            values = [
                str(index + 1), rule.get("name", ""), rule.get("match", ""),
                rule.get("operator", ""), rule.get("value", ""), rule.get("destination", ""),
            ]
            for column, value in enumerate(values):
                self.rule_table.setItem(row, column, QTableWidgetItem(value))
            enabled = QCheckBox()
            enabled.setChecked(bool(rule.get("enabled", True)))
            enabled.toggled.connect(lambda checked, i=index: self._toggle_rule(i, checked))
            self.rule_table.setCellWidget(row, 6, enabled)
            delete = QPushButton("Delete")
            delete.clicked.connect(lambda checked=False, i=index: self._delete_rule(i))
            self.rule_table.setCellWidget(row, 7, delete)
        for column, width in enumerate((60, 130, 100, 110, 90, 150, 70, 80)):
            self.rule_table.setColumnWidth(column, width)

    def _toggle_rule(self, index: int, enabled: bool) -> None:
        if 0 <= index < len(self.custom_rules):
            self.custom_rules[index]["enabled"] = enabled
            self._save_rules()

    def _delete_rule(self, index: int) -> None:
        if 0 <= index < len(self.custom_rules):
            self.custom_rules.pop(index)
            self._save_rules()
            self._render_rules()

    def _move_rule(self, direction: int) -> None:
        row = self.rule_table.currentRow()
        target = row + direction
        if row < 0 or target < 0 or target >= len(self.custom_rules):
            return
        self.custom_rules[row], self.custom_rules[target] = self.custom_rules[target], self.custom_rules[row]
        self._save_rules()
        self._render_rules()
        self.rule_table.selectRow(target)

    def _build_category_card(self, category: str, items: list[dict]) -> QFrame:
        card = QFrame()
        card.setObjectName("summaryCard")
        card.setFixedWidth(330)
        card.setFixedHeight(300)
        card.setStyleSheet(
            "QFrame { background:#f3dfb2; border:1px solid #d6b86a; border-radius:10px; }"
            "QLabel { color:#4a3820; }"
        )
        layout = QVBoxLayout(card)
        layout.setContentsMargins(12, 10, 12, 10)
        heading = QLabel(f"FOLDER  {category}  ({len(items)})")
        heading.setObjectName("cardTitle")
        heading.setStyleSheet("color:#4a3820; font-weight:700;")
        heading.setToolTip(
            f"Destination folder: {Path(self.source.text()) / category}\n"
            f"Contains {len(items)} proposed file move(s)."
        )
        self.preview_tooltip.attach(heading, heading.toolTip())
        heading.setToolTip("")
        layout.addWidget(heading)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        body = QWidget()
        flow = FlowLayout(4, 8)
        body.setLayout(flow)
        scroll.setWidget(body)
        layout.addWidget(scroll)
        for item in items:
            tile = QFrame()
            tile.setObjectName("summaryCard")
            tile.setFixedSize(150, 112)
            extension = Path(item["name"]).suffix.casefold()
            if not extension:
                background, text = "#d7dce2", "#263342"
            elif extension == ".txt":
                background, text = "#ffffff", "#263342"
            else:
                category_colors = {
                    "Images": "#dbeafe", "Videos": "#e9d5ff", "Audio": "#dcfce7",
                    "Documents": "#e0f2fe", "Archives": "#fed7aa",
                    "Executables": "#fecaca", "Development": "#cffafe",
                    "Other": "#e5e7eb",
                }
                background = category_colors.get(
                    categorize_extension(extension),
                    "#e5e7eb",
                )
                text = "#263342"
            tile.setStyleSheet(
                f"QFrame {{ background:{background}; border:1px solid #cbd5e1; "
                f"border-radius:8px; }} QLabel {{ color:{text}; }}"
            )
            tile_layout = QVBoxLayout(tile)
            tile_layout.setContentsMargins(8, 6, 8, 6)
            name = QLabel(item["name"])
            name.setWordWrap(True)
            name.setMaximumHeight(48)
            name.setMinimumHeight(42)
            name.setStyleSheet(f"color:{text}; font-weight:600;")
            name.setToolTip(
                f"Original: {item['source']}\n"
                f"Destination: {item['destination']}\n"
                f"Size: {self._format_size(item['size'])}\n"
                f"Conflict: {item['conflict']}"
            )
            self.preview_tooltip.attach(name, name.toolTip())
            name.setToolTip("")
            size = QLabel(self._format_size(item["size"]))
            size.setObjectName("muted")
            size.setStyleSheet(f"color:{text};")
            conflict = QLabel("Safe rename" if "renamed" in item["conflict"] else "No conflict")
            conflict.setObjectName("muted")
            conflict.setStyleSheet(f"color:{text};")
            tile_layout.addWidget(name)
            tile_layout.addWidget(size)
            tile_layout.addWidget(conflict)
            flow.addWidget(tile)
        return card

    @staticmethod
    def _clear_layout(layout) -> None:
        while layout.count():
            item = layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.deleteLater()

    @staticmethod
    def _format_size(size: int) -> str:
        value = float(size)
        for unit in ("B", "KB", "MB", "GB", "TB"):
            if value < 1024 or unit == "TB":
                return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
            value /= 1024
        return f"{value:.1f} TB"

    def apply(self) -> None:
        if not self.preview_items:
            self.preview()
            if not self.preview_items:
                QMessageBox.warning(self, "Organizer", "Create a preview first.")
                return
        answer = QMessageBox.question(self, "Confirm organization", f"Move {len(self.preview_items)} file(s)? Existing destinations will be renamed safely.")
        if answer != QMessageBox.StandardButton.Yes:
            return
        source = Path(self.source.text())
        if not source.exists() or not source.is_dir():
            QMessageBox.warning(self, "Organizer", "Source folder is no longer available.")
            return
        temp = Path(tempfile.mkdtemp(prefix=".aether-organizer-", dir=str(source)))
        staged: dict[str, Path] = {}
        successes = 0
        failures = 0
        try:
            for index, item in enumerate(self.preview_items):
                staged_path = temp / f"{index:08d}-{item['name']}"
                try:
                    shutil.move(item["source"], str(staged_path))
                    staged[item["source"]] = staged_path
                except Exception as exc:
                    failures += 1
                    self.database.add_history(
                        "Move", item["source"], item["destination"], "Failed", str(exc), False
                    )
                    for original, staged_file in staged.items():
                        try:
                            shutil.move(str(staged_file), original)
                        except Exception:
                            pass
                    QMessageBox.warning(
                        self,
                        "Organizer",
                        f"Could not stage {item['name']}. Previous staged files were restored.",
                    )
                    return

            for item in self.preview_items:
                staged_path = staged.get(item["source"])
                if staged_path is None:
                    continue
                try:
                    moved = safe_move(str(staged_path), item["destination"], conflict="rename")
                    self.database.add_history(
                        "Move", item["source"], str(moved), "Success", undo_supported=True
                    )
                    successes += 1
                except Exception as exc:
                    failures += 1
                    self.database.add_history(
                        "Move", item["source"], item["destination"], "Failed", str(exc), False
                    )
                    try:
                        shutil.move(str(staged_path), item["source"])
                    except Exception:
                        pass
        finally:
            for original, staged_file in staged.items():
                if staged_file.exists():
                    try:
                        shutil.move(str(staged_file), original)
                    except Exception:
                        pass
            try:
                temp.rmdir()
            except OSError:
                pass
        QMessageBox.information(
            self,
            "Organizer",
            f"Moved {successes} file(s). {failures} failed. Failed moves are recorded in History.",
        )
        self.preview()

    def _organization_mode(self) -> str:
        return {
            "Smart auto": "smart",
            "By type": "type",
            "By size": "size",
            "By name": "name",
            "By creation date/time": "date",
            "Move all to root": "all_root",
        }.get(self.sort_mode.currentText(), "smart")
