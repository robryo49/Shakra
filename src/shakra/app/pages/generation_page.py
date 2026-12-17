from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QFrame, QVBoxLayout, QPushButton

from ..widgets.vertical_list import ListItemStatus
from ...resources import scan_campaigns
from ..widgets import QVerticalList


class GenerationPage(QWidget):
    def __init__(self):
        super().__init__()

        spacing = 16

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(24, 24, 24, 24)
        self._layout.setSpacing(spacing)

        self._frames_layout = QHBoxLayout()
        self._frames_layout.setSpacing(spacing)
        self._layout.addLayout(self._frames_layout)

        self._campaigns_list = QVerticalList("Campaigns", "No campaigns detected")
        self._campaigns_list.setMaximumWidth(384)
        self._frames_layout.addWidget(self._campaigns_list)

        self._regions_list = QVerticalList("Regions", "No campaign selected")
        self._regions_list.setMaximumWidth(384)
        self._frames_layout.addWidget(self._regions_list)

        self._details_frame= QFrame()
        self._details_frame.setObjectName("frame")
        self._details_frame.setMinimumWidth(384)
        self._frames_layout.addWidget(self._details_frame)

        self._buttons_frame = QFrame()
        self._buttons_frame.setObjectName("frame")
        self._buttons_frame.setFixedHeight(64)
        self._layout.addWidget(self._buttons_frame)

        self._buttons_layout = QHBoxLayout(self._buttons_frame)
        self._buttons_layout.setSpacing(spacing)
        self._buttons_layout.setContentsMargins(8, 8, 8, 8)

        self._buttons_layout.addStretch()

        self._export_button = QPushButton("Export")
        self._export_button.setObjectName("button")
        self._export_button.setFixedSize(192, 48)
        self._export_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._buttons_layout.addWidget(self._export_button)

    def set_mods(self, mods: list):
        campaigns = scan_campaigns(mods)

        for campaign in campaigns:
            self._campaigns_list.add_item(
                campaign, campaign.name + (" (Not Playable)" if not campaign.playable else ""),
                ListItemStatus("Not generated", "red")
            )

