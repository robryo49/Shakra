from dataclasses import dataclass
from typing import cast

from .campaign import Campaign
from .conditional_link import ExclusiveRoom, HiddenRoom, Redirection
from .room import Room, Gate
from ..resources import RegionPaths


@dataclass
class Region:
    id: str
    name: str
    subregions: list[str]

    paths: RegionPaths

    rooms: dict[str, Room]
    gates: dict[str, Gate]

    exclusive_rooms: list[ExclusiveRoom]
    hidden_rooms: list[HiddenRoom]
    redirections: list[Redirection]

    equivalences: dict[str, str]

    def get_connected_regions(self, starting_room: str, campaign: Campaign):

        regions = set()
        queue = [starting_room]
        visited = set()

        campaign_id = campaign.id

        exclusive = {}
        for r in self.exclusive_rooms:
            exclusive.setdefault(r.room_id, set()).update(r.campaigns)
        hidden = {}
        for r in self.hidden_rooms:
            hidden.setdefault(r.room_id, set()).update(r.campaigns)

        while queue:
            room_id = queue.pop(0)
            room = self.rooms.get(room_id)

            if not room or room_id in visited:
                continue

            visited.add(room_id)
            if room.is_gate():
                room = cast(Gate, room)
                for region in room.regions.intersection(campaign.region_ids).difference([self.id]):
                    regions.add((region, room_id))

            for i, connected in enumerate(room.connections):
                for r in self.redirections:
                    if r.source == room_id and campaign_id in r.campaigns:
                        if isinstance(r.old, int) and i+1==r.old:
                            connected = r.new
                        elif r.old == connected:
                            connected = r.new

                valid = connected != "DISCONNECTED"
                if connected in exclusive and campaign_id not in exclusive[connected]:
                    valid = False
                if connected in hidden and campaign_id in hidden[connected]:
                    valid = False

                if valid:
                    queue.append(connected)

        return regions
