from pathlib import Path
from typing import Optional, Callable

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QWidget, QHBoxLayout, QFrame, QVBoxLayout, QPushButton, QStackedWidget

from ..widgets import QSelectableVerticalList, ListItemStatus
from ..widgets.campaign_details_frame import QCampaignDetailsFrame
from ..widgets.details_frame import QDetailsFrame
from ..widgets.region_details_frame import QRegionDetailsFrame
from ..widgets.vertical_list_menu import QVerticalListMenu
from ...core import Mod, Campaign, Region
from ...resources import discover_campaigns, discover_regions


class GenerationPage(QWidget):
    def __init__(self):
        super().__init__()

        self._game_folder: Path
        self._mods: dict[str, Mod] = {}
        self._regions: dict[str, Region] = {}
        self._campaigns: dict[str, Campaign] = {}
        self._opened_campaign_id: Optional[str] = None

        spacing = 16

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(24, 24, 24, 24)
        self._layout.setSpacing(spacing)

        self._frames_layout = QHBoxLayout()
        self._frames_layout.setSpacing(spacing)
        self._layout.addLayout(self._frames_layout)


        campaign_actions: dict[str, Callable | tuple[Callable, Callable]] = {
            "Generate Selected": (lambda items, selected_items: len(selected_items) >= 1, lambda s: print(s)),
            "Generate All": (lambda items, selected_items: len(items) > 0, lambda s: print(s))
        }
        self._campaigns_list = QSelectableVerticalList("Campaigns", "No campaigns detected", campaign_actions, multi_select=False)
        self._campaigns_list.setMaximumWidth(384)
        self._campaigns_list.selectionChanged.connect(self._campaign_selection_changed)
        self._frames_layout.addWidget(self._campaigns_list)


        region_actions: dict[str, Callable | tuple[Callable, Callable]] = {
            "Generate Selected": (lambda items, selected_items: len(selected_items) >= 1, lambda s: print(s)),
            "Generate All": (lambda items, selected_items: len(items) > 0, lambda s: print(s))
        }
        self._regions_list_menu = QVerticalListMenu("Regions", "No campaign selected",
            lambda title: QSelectableVerticalList(title, "No region in the selected campaign", region_actions, multi_select=False)
        )
        self._regions_list_menu.setMaximumWidth(384)
        self._frames_layout.addWidget(self._regions_list_menu)


        self._details_frames = QStackedWidget()
        self._frames_layout.addWidget(self._details_frames)

        self._empty_details_frame = QDetailsFrame("Nothing Selected")
        self._empty_details_frame.setMinimumWidth(384)
        self._details_frames.addWidget(self._empty_details_frame)

        self._campaigns_details_frame = QCampaignDetailsFrame()
        self._campaigns_details_frame.setMinimumWidth(384)
        self._details_frames.addWidget(self._campaigns_details_frame)

        self._regions_details_frame = QRegionDetailsFrame()
        self._regions_details_frame.setMinimumWidth(384)
        self._details_frames.addWidget(self._regions_details_frame)

        self._details_frames.setCurrentWidget(self._empty_details_frame)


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

    def set_game_folder_path(self, path: Path) -> None:
        self._game_folder = path

    def set_mods(self, mods: dict[str, Mod]):
        self._mods = mods
        self._discover_campaigns()
        self._discover_regions()

        for campaign in self._campaigns.values():
            campaign.create_views(self._regions)

        self._update_campaigns_list()
        self._build_regions_menues()
        self._show_campaign_regions(None)

    def _discover_regions(self):
        self._regions = discover_regions(self._campaigns, self._mods, self._game_folder)

    def _discover_campaigns(self):
        self._campaigns = discover_campaigns(self._mods)


    def _update_campaigns_list(self):
        self._campaigns_details_frame.set_campaigns(self._campaigns)
        self._campaigns_list.remove_all()
        for campaign in self._campaigns.values():
            name = campaign.name + (" (not playable)" if not campaign.playable else "")
            status = ListItemStatus("Not Generated", "red")
            self._campaigns_list.add_item(campaign, name, status)

    def _build_regions_menues(self):
        self._regions_list_menu.remove_all_menues()
        for campaign in self._campaigns.values():
            menu_name = f"{campaign.name} Regions"
            region_list = self._regions_list_menu.add_menu(campaign.id, menu_name)
            region_list.selectionChanged.connect(self._region_selection_changed)

            views = sorted(campaign.region_views.values(), key=lambda v: v.region.id)
            for view in views:
                region = view.region
                item_name = f"({region.id}) {region.name}"
                item_status = ListItemStatus("Not Generated", "red")
                region_list.add_item(view, item_name, item_status)

    def _show_campaign_regions(self, campaign_id: Optional[str]):
        self._opened_campaign_id = campaign_id
        if campaign_id is None:
            self._regions_list_menu.set_menu(None)
        else:
            self._regions_list_menu.set_menu(campaign_id)
            self._regions_list_menu.current().clear_selection()

    def _campaign_selection_changed(self, selected_campaigns: set[Campaign], new_selected: Optional[Campaign]):
        campaign_id = new_selected.id if new_selected else None
        if campaign_id == self._opened_campaign_id:
            return

        self._show_campaign_regions(campaign_id)
        self._open_campaign_details(campaign_id)

    def _region_selection_changed(self, selected_regions: set[Region.View], new_selected: Optional[Region.View]):
        campaign_id = self._opened_campaign_id
        if campaign_id is None:
            self._open_empty_details_frame()
            return

        if new_selected is not None:
            self._open_region_details(new_selected, campaign_id)
            return

        if selected_regions:
            view = next(iter(selected_regions))
            if view.region.id != self._regions_details_frame.current_region():
                self._open_region_details(view, campaign_id)
            return

        self._open_campaign_details(campaign_id)

    def _open_empty_details_frame(self):
        self._details_frames.setCurrentWidget(self._empty_details_frame)

    def _open_campaign_details(self, campaign: Optional[str]):
        if campaign is None:
            self._open_empty_details_frame()
            return

        self._details_frames.setCurrentWidget(self._campaigns_details_frame)
        self._campaigns_details_frame.open_campaign(campaign)

    def _open_region_details(self, region_view: Region.View, campaign_id: str):
        self._details_frames.setCurrentWidget(self._regions_details_frame)
        self._regions_details_frame.open_region(region_view, campaign_id)
