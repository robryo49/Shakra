from typing import Any, Optional, Callable

from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QPushButton, QHBoxLayout, QLabel, QButtonGroup, QApplication

from .vertical_list import QVerticalList, ListItemStatus


class QSelectableVerticalList(QVerticalList):
    selectionChanged = pyqtSignal(set, arguments=[])

    def __init__(self, title: str, empty_list_message: str="Nothing to show",
                 footer_actions: Optional[dict[str, Callable | tuple[Callable, Callable]]] = None,
                 multi_select: bool = True):
        super().__init__(
            title, empty_list_message,
            {action_name: (action[1] if isinstance(action, tuple) else action)
             for action_name, action in footer_actions.items()} if footer_actions else None
        )

        self._allow_multi_select = multi_select

        self._button_group = QButtonGroup()
        self._button_group.setExclusive(False)
        self._button_group.buttonToggled.connect(self._item_selected)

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
        self._button_group.addButton(row)
        self._check_actions_conditions()

    def remove_item(self, item: Any):
        if item in self._items:
            self._button_group.removeButton(self._items[item])

        super().remove_item(item)
        self._check_selection_change()
        self._check_actions_conditions()

    def remove_all(self):
        for button in self._button_group.buttons():
            self._button_group.removeButton(button)

        super().remove_all()
        self._check_selection_change()
        self._check_actions_conditions()

    def selected_items(self):
        return self._selected_items

    def last_selected_item(self):
        return self._last_selected

    def _get_selected_items(self) -> set[Any]:
        return set(item for item, button in self._items.items() if button.isChecked())

    def _check_selection_change(self):
        new = self._get_selected_items()
        if new != self._selected_items:
            self._selected_items = new
            self._selection_changed()

    def _selection_changed(self):
        self.selectionChanged.emit(self._selected_items)
        self._check_actions_conditions()

    def _check_actions_conditions(self):
        for action_name, condition in self._footer_actions_conditions.items():
            self.set_action_hidden(action_name, not condition(self._items, self._selected_items))


    def _item_selected(self, item: Row):
        if not item.isChecked() or (QApplication.keyboardModifiers() & QApplication.keyboardModifiers().ShiftModifier):
            self._check_selection_change()
            return

        for i, row in self._items.items():
            if row is not item:
                row.setChecked(False)
            else:
                self._last_selected = i

        self._check_selection_change()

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
