from __future__ import annotations

from typing import TYPE_CHECKING, Optional

import networkx as nx

from .conditional_link import ExclusiveRoom, HiddenRoom, Redirection, RoomTeleportConnection
from .room import Room, Gate
from ..resources import RegionPaths

if TYPE_CHECKING:
    from .campaign import Campaign


class Region:
    def __init__(self, region_id: str, name: str, campaign_specific_names: dict[str, str],
                 subregions: set[str], paths: RegionPaths, rooms: dict[str, Room], gates: dict[str, Gate],
                 exclusive_rooms: list[ExclusiveRoom], hidden_rooms: list[HiddenRoom], redirections: list[Redirection],
                 teleports: list[RoomTeleportConnection], equivalences: dict[str, str]):
        self.id: str = region_id
        self.name: str = name
        self.campaign_specific_names: dict[str, str] = campaign_specific_names

        self.subregions: set[str] = subregions

        self.paths: RegionPaths = paths

        self.rooms: dict[str, Room] = rooms
        self.gates: dict[str, Gate] = gates

        self.exclusive_rooms: list[ExclusiveRoom] = exclusive_rooms
        self.hidden_rooms: list[HiddenRoom] = hidden_rooms
        self.redirections: list[Redirection] = redirections
        self.teleports: list[RoomTeleportConnection] = teleports

        self.equivalences: dict[str, str] = equivalences

        self.views = {}

    class View:
        def __init__(self, region: Region, view_campaign: Optional[Campaign], source_room: Optional[str] = None):
            self.id = region.id
            self.name = region.campaign_specific_names.get(view_campaign.id, region.name) if view_campaign else region.name
            self.region = region
            self.campaign = view_campaign

            self.rooms: set[str] = set()
            self.gates = set()
            self.shelters = set()

            self.connections: dict[str, list[str]] = {}
            self.region_connections: list[tuple[str, str, str]] = []
            self.room_graph = nx.Graph()

            self._init_connections()
            self._init_graph(source_room)
            self._init_rooms()
            self._init_region_connections()

        def _get_rooms_to_remove(self):
            campaign_id = self.campaign.id if self.campaign else None
            exclusive = {}
            for r in self.region.exclusive_rooms:
                exclusive.setdefault(r.room_id, set()).update(r.campaigns)
            hidden = {}
            for r in self.region.hidden_rooms:
                hidden.setdefault(r.room_id, set()).update(r.campaigns)

            rooms_to_remove = set()
            for room, campaigns in exclusive.items():
                if campaign_id not in campaigns:
                    rooms_to_remove.add(room)
            for room, campaigns in hidden.items():
                if campaign_id in campaigns:
                    rooms_to_remove.add(room)
            return rooms_to_remove

        def _init_connections(self):
            redirections: dict[str, dict[int, str]] = {}

            if self.campaign is not None:
                for redirection in self.region.redirections:
                    if self.campaign.id not in redirection.campaigns:
                        continue
                    source = redirection.source
                    if isinstance(redirection.old, int):
                        old = (redirection.old-1)
                        redirections.setdefault(source, {}).update({old: redirection.new})
                    elif redirection in self.region.rooms[source].connections:
                        old = self.region.rooms[source].connections.index(redirection.old)
                        redirections.setdefault(source, {}).update({old: redirection.new})

            self.connections.clear()
            for room in self.region.rooms.values():
                connections = list(room.connections)
                for i, new in redirections.get(room.id, {}).items():
                    connections[i] = new
                self.connections[room.id] = connections

        def _init_region_connections(self):
            self.region_connections.clear()
            for gate_id in self.gates:
                gate = self.region.gates[gate_id]
                gate_regions = set(gate.regions)

                if self.campaign:
                    gate_regions.intersection_update(self.campaign.story_regions)
                gate_regions -= {self.region.id}
                for region in gate_regions:
                    self.region_connections.append((gate.id, gate.id, region))

            for teleport in self.region.teleports:
                if self.campaign and self.campaign.id in teleport.campaigns:
                    if teleport.source_region == self.id:
                        self.region_connections.append((teleport.source_room, teleport.target_room, teleport.target_region))

        def _init_rooms(self):
            self.rooms = set(self.room_graph.nodes)

            self.gates.clear()
            self.shelters.clear()
            for room in self.rooms:
                room = self.region.rooms[room]
                if room.is_gate():
                    self.gates.add(room.id)
                if room.is_shelter():
                    self.shelters.add(room.id)

        def _init_graph(self, source_room: Optional[str] = None):
            self.room_graph = nx.Graph(self.connections)
            self.room_graph.remove_nodes_from(["DISCONNECTED"])
            self.room_graph.remove_nodes_from(self._get_rooms_to_remove())

            if source_room is not None and self.room_graph.has_node(source_room):
                self.rooms = nx.node_connected_component(self.room_graph, source_room)
                self.room_graph.remove_nodes_from(set(self.room_graph.nodes) - self.rooms)

        def get_connected_regions(self) -> set[str]:
            return set(region for source_room, target_room, region in self.region_connections)

    def create_view(self, campaign: Campaign, source_room: Optional[str] = None) -> Region.View:
        self.views[campaign.id] = Region.View(self, campaign, source_room)
        return self.views[campaign.id]

