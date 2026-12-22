from typing import Any, Callable

from PyQt6.QtWidgets import QStackedWidget

from .vertical_list import QVerticalList


class QVerticalListMenu(QStackedWidget):
    def __init__(self, default_title: str, default_empty_label: str, list_factory: Callable[[str], QVerticalList]):
        super().__init__()
        self._list_factory = list_factory
        self._menues = {}

        self._default_menu = list_factory(default_title)
        self._default_menu._empty_list_label.setText(default_empty_label)

        self._menues[None] = self._default_menu
        self.addWidget(self._default_menu)
        self.setCurrentWidget(self._default_menu)

        self._current_menu = self._default_menu

    def current(self) -> QVerticalList:
        return self._current_menu

    def add_menu(self, key: Any, title: str):
        vertical_list = self._list_factory(title)
        self._menues[key] = vertical_list
        self.addWidget(vertical_list)
        self.setCurrentWidget(self._current_menu)

    def set_menu(self, key: Any):
        vertical_list = self._menues.get(key, None)
        self.setCurrentWidget(vertical_list)
        self._current_menu = vertical_list

