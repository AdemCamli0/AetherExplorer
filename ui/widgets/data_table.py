from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTableWidget, QTableWidgetItem, QAbstractItemView, QHeaderView


class DataTable(QTableWidget):
    def __init__(self, columns: list[str], parent=None):
        super().__init__(0, len(columns), parent)
        self.setHorizontalHeaderLabels(columns)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.setAlternatingRowColors(True)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.verticalHeader().setVisible(False)
        self.horizontalHeader().setStretchLastSection(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
        self.verticalHeader().setDefaultSectionSize(32)
        self.setSortingEnabled(False)
        self._sort_column: int | None = None
        self._sort_order = Qt.SortOrder.AscendingOrder
        header = self.horizontalHeader()
        header.setSectionsClickable(True)
        header.setHighlightSections(False)
        for column in range(len(columns)):
            header_item = self.horizontalHeaderItem(column)
            if header_item is not None:
                header_item.setToolTip(f"Click to sort by {columns[column].lower()}. Click again to reverse.")
        header.sectionClicked.connect(self._header_clicked)

    def _header_clicked(self, column: int) -> None:
        self.sort_by_column(column)

    def sort_by_column(self, column: int, order: Qt.SortOrder | None = None) -> None:
        if order is None:
            if self._sort_column == column:
                self._sort_order = (
                    Qt.SortOrder.DescendingOrder
                    if self._sort_order == Qt.SortOrder.AscendingOrder
                    else Qt.SortOrder.AscendingOrder
                )
            else:
                self._sort_column = column
                self._sort_order = Qt.SortOrder.AscendingOrder
        else:
            self._sort_column = column
            self._sort_order = order

        self.horizontalHeader().setSortIndicator(column, self._sort_order)
        rows = []
        for row in range(self.rowCount()):
            items = [self.takeItem(row, col) for col in range(self.columnCount())]
            key_item = items[column]
            raw_value = key_item.data(Qt.ItemDataRole.UserRole) if key_item else None
            if isinstance(raw_value, (int, float)):
                key = (0, raw_value)
            else:
                key = (1, key_item.text().casefold() if key_item else "")
            rows.append((key, items))

        rows.sort(key=lambda row: row[0], reverse=self._sort_order == Qt.SortOrder.DescendingOrder)
        self.setRowCount(0)
        for _, items in rows:
            row = self.rowCount()
            self.insertRow(row)
            for col, item in enumerate(items):
                if item is not None:
                    self.setItem(row, col, item)

    def add_rows(self, rows: list[list[str]], file_size_columns: set[int] | None = None) -> None:
        self.setRowCount(0)
        file_size_columns = file_size_columns or set()
        for row_index, values in enumerate(rows):
            self.insertRow(row_index)
            for col, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setData(Qt.ItemDataRole.UserRole, int(value)) if col in file_size_columns and str(value).isdigit() else None
                self.setItem(row_index, col, item)
