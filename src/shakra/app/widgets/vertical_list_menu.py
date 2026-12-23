from typing import Any, Callable

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import QStackedWidget

from .selectable_vertical_list import QSelectableVerticalList


class QVerticalListMenu(QStackedWidget):
    selectionChanged = pyqtSignal(set, object)

    def __init__(self, default_title: str, default_empty_label: str, list_factory: Callable[[str], QSelectableVerticalList]):
        super().__init__()
        self._list_factory = list_factory
        self._menues = {}

        self._default_menu = list_factory(default_title)
        self._default_menu.set_empty_list_label(default_empty_label)

        self._menues[None] = self._default_menu
        self.addWidget(self._default_menu)
        self.setCurrentWidget(self._default_menu)

        self._current_menu_key = None
        self._current_menu = self._default_menu

    def current_menu_key(self):
        return self._current_menu_key

    def current(self) -> QSelectableVerticalList:
        return self._current_menu

    def add_menu(self, key: Any, title: str) -> QSelectableVerticalList:
        vertical_list = self._list_factory(title)
        vertical_list.selectionChanged.connect(self.selectionChanged.emit)
        self._menues[key] = vertical_list
        self.addWidget(vertical_list)
        self.setCurrentWidget(self._current_menu)
        return vertical_list

    def set_menu(self, key: Any):
        self._current_menu_key = key
        vertical_list = self._menues.get(key, None)
        if vertical_list is None:
            vertical_list = self._default_menu
            self._current_menu_key = None
        self.setCurrentWidget(vertical_list)
        self._current_menu = vertical_list

    def remove_all_menues(self):
        for key in list(self._menues.keys()):
            if key is None:
                continue
            vertical_list = self._menues.pop(key)
            self.removeWidget(vertical_list)
            vertical_list.deleteLater()
        self.set_menu(None)

