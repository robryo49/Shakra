from typing import Optional

from .details_frame import QDetailsFrame
from ...core import Region


class QRegionDetailsFrame(QDetailsFrame):
    def __init__(self):
        super().__init__("")

        self._current_view: Optional[Region.View] = None
        self._current_campaign: Optional[str] = None
        self._current_region: Optional[str] = None

    def current_campaign(self):
        return self._current_campaign

    def current_region(self):
        return self._current_region

    def current_view(self):
        return self._current_view

    def open_region(self, region_view: Region.View, campaign_id: str):
        if region_view is None:
            return

        self._current_view = region_view
        self._current_campaign = campaign_id
        self._current_region = region_view.region.id

        campaign_name = region_view.campaign.name if region_view.campaign else campaign_id
        self.set_title(f"{region_view.region.name} ({campaign_name})")
