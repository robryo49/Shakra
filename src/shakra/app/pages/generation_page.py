from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QFrame, QVBoxLayout, QPushButton

from ..widgets import QVerticalList, QSelectableVerticalList, ListItemStatus
from ..widgets.vertical_list_menu import QVerticalListMenu
from ...core import Mod, Campaign, Region
from ...resources import discover_campaigns, discover_regions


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

        self._campaigns_list = QSelectableVerticalList("Campaigns", "No campaigns detected", {
            "Generate Selected": (lambda i, s: len(s) >= 1, lambda s: print(s)),
            "Generate All": (lambda i, s: len(i) > 0, lambda s: print(s))
        })
        self._campaigns_list.setMaximumWidth(384)
        self._campaigns_list.selectionChanged.connect(lambda s, i: self._campaign_selected(i))
        self._frames_layout.addWidget(self._campaigns_list)

        self._regions_list_menu = QVerticalListMenu("Regions", "No campaign selected",
            lambda title: QSelectableVerticalList(title, "No region in the selected campaign", {
                "Generate Selected": (lambda i, s: len(s) >= 1, lambda s: print(s)),
                "Generate All": (lambda i, s: len(i) > 0, lambda s: print(s))
            })
        )
        self._regions_list_menu.setMaximumWidth(384)
        self._frames_layout.addWidget(self._regions_list_menu)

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

        self._game_folder: Path
        self._mods: dict[str, Mod] = {}
        self._regions: dict[str, Region] = {}
        self._campaigns: dict[str, Campaign] = {}

    def set_game_folder_path(self, path: Path) -> None:
        self._game_folder = path

    def set_mods(self, mods: dict[str, Mod]):
        self._mods = mods
        self._discover_campaigns()
        self._discover_regions()

    def _discover_regions(self):
        self._regions = discover_regions(self._campaigns, self._mods, self._game_folder)

    def _discover_campaigns(self):
        self._campaigns = discover_campaigns(self._mods)

        self._campaigns_list.remove_all()
        for campaign in self._campaigns.values():
            self._campaigns_list.add_item(
                campaign, campaign.name + (" (not playable)" if not campaign.playable else ""),
                ListItemStatus("Not Generated", "red")
            )

    def _campaign_selected(self, campaign: Optional[Campaign]):
        if campaign:
            print(campaign.id)
