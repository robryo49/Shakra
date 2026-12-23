from typing import Any, Optional, Callable

from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QLabel, QApplication

from .vertical_list import QVerticalList, ListItemStatus


class QSelectableVerticalList(QVerticalList):
    selectionChanged = pyqtSignal(set, object)

    def __init__(self, title: str, empty_list_message: str="Nothing to show",
                 footer_actions: Optional[dict[str, Callable | tuple[Callable, Callable]]] = None,
                 multi_select: bool = True):
        super().__init__(
            title, empty_list_message,
            {action_name: (action[1] if isinstance(action, tuple) else action)
             for action_name, action in footer_actions.items()} if footer_actions else None
        )

        self._allow_multi_select = multi_select

        self._items: dict[Any, QSelectableVerticalList.Row] = {}
        self._selected_items: set[Any] = set()
        self._last_selected = None

        self._footer_actions_conditions = {
            action_name: action[0] for action_name, action in footer_actions.items() if isinstance(action, tuple)
        } if footer_actions else {}

        self._check_actions_conditions()

    def add_item(self, item: Any, name: Any, status: Optional[ListItemStatus] = None):
        super().add_item(item, name, status)

        row = self._items[item]
        row.toggled.connect(lambda checked, r=row: self._row_toggled(r, checked))
        self._check_actions_conditions()

    def remove_item(self, item: Any):
        super().remove_item(item)
        self._check_selection_change()
        self._check_actions_conditions()

    def remove_all(self):
        super().remove_all()
        self._check_selection_change()
        self._check_actions_conditions()

    def clear_selection(self):
        self._set_rows_checked(self._get_selected_buttons(), False)
        self._last_selected = None
        self._check_selection_change()
        self._check_actions_conditions()

    def selected_items(self):
        return set(self._selected_items)

    def last_selected_item(self):
        return self._last_selected

    def _get_selected_items(self) -> set[Any]:
        return set(item for item, row in self._items.items() if row.isChecked())

    def _get_selected_buttons(self) -> set[Row]:
        return set(row for row in self._items.values() if row.isChecked())

    def _check_selection_change(self, new_item: Any = None):
        new = self._get_selected_items()
        if new != self._selected_items:
            self._selected_items = new
            self.selectionChanged.emit(set(self._selected_items), new_item)
            self._check_actions_conditions()

    def _check_actions_conditions(self):
        for action_name, condition in self._footer_actions_conditions.items():
            self.set_action_hidden(action_name, not condition(self._items, self._selected_items))

    def _is_multi_select_click(self) -> bool:
        if not self._allow_multi_select:
            return False
        modifiers = QApplication.keyboardModifiers()
        return bool(modifiers & (Qt.KeyboardModifier.ControlModifier | Qt.KeyboardModifier.ShiftModifier))

    def _set_rows_checked(self, rows, checked: bool):
        for row in rows:
            row.blockSignals(True)
            row.setChecked(checked)
            row.blockSignals(False)

    def _row_toggled(self, row: Row, checked: bool):
        item = next((item for item, r in self._items.items() if r is row), None)

        if checked:
            self._last_selected = item

            if not self._is_multi_select_click():
                others = set(r for r in self._items.values() if r is not row and r.isChecked())
                self._set_rows_checked(others, False)

        self._check_selection_change(item if checked else None)

    def __len__(self):
        return len(self._items)

    class Row(QPushButton):
        def __init__(self, name: str):
            super().__init__()
            self.setObjectName("vertical-list-row")
            self.setFixedHeight(28)
            self.setCheckable(True)
            self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

            self._layout = QHBoxLayout(self)
            self._layout.setContentsMargins(8, 4, 8, 4)

            self._name_label = QLabel(name)
            self._name_label.setObjectName("row-label")
            self._layout.addWidget(self._name_label)

            self._layout.addStretch()

            self._status_label = QLabel("")
            self._status_label.setObjectName("row-status-label")
            self._layout.addWidget(self._status_label)

        def set_status(self, status: Optional[ListItemStatus]):
            if status:
                self._status_label.setText(status.name)
                self._status_label.setProperty("status", status.type)
            else:
                self._status_label.setText("")
                self._status_label.setProperty("status", None)
