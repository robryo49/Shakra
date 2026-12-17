from dataclasses import dataclass
from typing import Literal, Optional, Any

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QVBoxLayout, QLabel, QWidget, QScrollArea

from ..widgets import QCenteredLabel


@dataclass
class ListItemStatus:
    name: str
    type: Literal["green", "orange", "red"]


class QVerticalList(QFrame):
    def __init__(self, title: str, empty_list_message: str="Nothing to show"):
        super().__init__()
        self.setObjectName("frame")

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(8, 8, 8, 8)

        self._header = QCenteredLabel(title)
        self._header.setObjectName("vertical-list-header")
        self._header.setFont(QFont("Rodondo", 32))
        self._header.center()
        self._layout.addWidget(self._header, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._scroll_area = QScrollArea()
        self._scroll_area.setObjectName("vertical-list-scroll-area")
        self._layout.addWidget(self._scroll_area)

        self._empty_list_label = QLabel(empty_list_message)
        self._empty_list_label.setObjectName("vertical-list-empty-label")
        self._empty_list_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._scroll_area.setWidget(self._empty_list_label)

        self._list = QWidget()
        self._list.setObjectName("vertical-list-scroll-widget")
        self._scroll_area.setWidgetResizable(True)

        self._list_layout = QVBoxLayout(self._list)
        self._list_layout.setSpacing(4)
        self._list_layout.setContentsMargins(4, 4, 4, 4)

        self._list_layout.addStretch()

        self._items: dict[Any, QVerticalList.Row] = {}

    def _check_for_empty_list(self):
        if self._items:
            self._scroll_area.setWidget(self._list)
        else:
            self._scroll_area.setWidget(self._empty_list_label)

    def add_item(self, item: Any, name: Any, status: Optional[ListItemStatus] = None):
        row = self._create_row(name)
        row.set_status(status)
        self._list_layout.insertWidget(len(self._items), row)
        self._items[item] = row

        self._check_for_empty_list()

    def remove_item(self, item: Any):
        row = self._items.pop(item, None)
        if row:
            self._list_layout.removeWidget(row)

        self._check_for_empty_list()

    def set_item_status(self, item: Any, status: ListItemStatus):
        row = self._items.get(item, None)
        if row:
            row.set_status(status)

    @classmethod
    def _create_row(cls, name):
        return cls.Row(name)

    class Row(QFrame):
        def __init__(self, name: str):
            super().__init__()
            self.setObjectName("vertical-list-row")

            self._layout = QHBoxLayout(self)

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
