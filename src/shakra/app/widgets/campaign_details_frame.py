from typing import Optional

from .details_frame import QDetailsFrame
from ...core import Campaign


class QCampaignDetailsFrame(QDetailsFrame):
    def __init__(self):
        super().__init__("")

        self._campaigns: dict[str, Campaign] = {}

        self._current_campaign: Optional[str] = None

    def current_campaign(self):
        return self._current_campaign

    def set_campaigns(self, campaigns: dict[str, Campaign]):
        self._campaigns = campaigns

    def open_campaign(self, campaign_id: str):
        if campaign_id not in self._campaigns:
            return

        self._current_campaign = campaign_id

        campaign = self._campaigns[campaign_id]
        self.set_title(campaign.name)

