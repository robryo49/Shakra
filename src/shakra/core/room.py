from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ..core import Campaign


@dataclass
class Room:
    id: str
    connections: list[str]
    tags: list[str]

    path: Path

    def is_gate(self):
        return "GATE" in self.tags

    def is_shelter(self):
        return "SHELTER" in self.tags

@dataclass
class Gate(Room):
    regions: set[str]

    def is_gate(self):
        return True

    def get_connected_regions(self, campaign: Campaign):
        return self.regions.union(campaign.region_ids)

@dataclass
class Shelter(Room):
    def is_shelter(self):
        return True

