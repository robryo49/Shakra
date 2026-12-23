from pathlib import Path

from .paths import RegionPaths
from .readers import (
    read_region_display_name_file, read_region_properties_file, read_region_world_file,
    read_region_equivalences_file, read_region_meta_properties_file
)
from .vanilla import VANILLA_EQUIVALENCES, TELEPORTS, ALL_CAMPAIGNS
from ..core import Room, Shelter, Gate, ExclusiveRoom, HiddenRoom, Redirection, Region, Campaign, RoomTeleportConnection


def load_region(region_id: str, paths: dict[str, RegionPaths], campaigns: dict[str, Campaign]) -> Region:
    region_paths = paths[region_id]

    display_name_path = region_paths.get_first_path(Path("DisplayName.txt"))
    campaign_specific_display_name_paths = {}
    for campaign_id in campaigns:
        if path := region_paths.get_first_path(Path(f"DisplayName-{campaign_id.lower()}.txt")):
            campaign_specific_display_name_paths[campaign_id] = path

    properties_path = region_paths.get_first_path(Path("Properties.txt"))
    world_xx_path = region_paths.get_first_path(Path(f"world_{region_id.upper()}.txt"))

    equivalences_path = region_paths.get_first_path(Path(f"Equivalences.txt"))
    meta_properties_path = region_paths.get_first_path(Path("MetaProperties.txt"))

    region_name = read_region_display_name_file(display_name_path)
    campaign_specific_names = {campaign_id: read_region_display_name_file(path) for campaign_id, path in campaign_specific_display_name_paths.items()}

    subregions, broken_shelters = read_region_properties_file(properties_path)

    equivalences: dict[str, str] = read_region_equivalences_file(equivalences_path) if equivalences_path else {}
    region_campaigns: set[str] = read_region_meta_properties_file(meta_properties_path, list(campaigns.keys())) if meta_properties_path else set()

    for campaign_id in region_campaigns:
        if campaign := campaigns.get(campaign_id, None):
            campaign.story_regions.add(region_id)

    rooms: dict[str, Room] = {}
    gates: dict[str, Gate] = {}

    rooms_connections_data, conditional_links_data = read_region_world_file(world_xx_path)
    for room_id, (connections, tags) in rooms_connections_data.items():
        if "SHELTER" in tags:
            if path := region_paths.get_first_room_path(Path(f"{room_id.upper()}.txt")):
                rooms[room_id] = Shelter(room_id, connections, tags, path)
        elif "GATE" in tags:
            if not (path := region_paths.get_first_room_path(Path(f"{room_id.upper()}.txt"))):
                for rp in paths.values():
                    if path := rp.get_first_room_path(Path(f"{room_id.upper()}.txt")):
                        break
            if path:
                room = Gate(room_id, connections, tags, path, {region_id})
                gates[room_id] = room
                rooms[room_id] = room
        else:
            if path := region_paths.get_first_room_path(Path(f"{room_id.upper()}.txt")):
                rooms[room_id] = Room(room_id, connections, tags, path)

    exclusive_rooms: list[ExclusiveRoom] = []
    hidden_rooms: list[HiddenRoom] = []
    redirections: list[Redirection] = []

    for conditional_link_campaigns, *values in conditional_links_data:
        if values[0] == "EXCLUSIVEROOM":
            exclusive_room = ExclusiveRoom(conditional_link_campaigns, values[1])
            exclusive_rooms.append(exclusive_room)

        elif values[0] == "HIDEROOM":
            hidden_room = HiddenRoom(conditional_link_campaigns, values[1])
            hidden_rooms.append(hidden_room)

        else:
            redirection = Redirection(conditional_link_campaigns, values[0], int(values[1]) if values[1].isdigit() else values[1], values[2])
            redirections.append(redirection)

    teleports: list[RoomTeleportConnection] = []
    for teleport in TELEPORTS:
        if teleport.source_region != region_id:
            continue
        elif ALL_CAMPAIGNS in teleport.campaigns:
            teleport_campaigns = list(campaigns.keys())
        else:
            teleport_campaigns = list(teleport.campaigns)
        teleports.append(RoomTeleportConnection(teleport_campaigns, teleport.source_room, teleport.source_region, teleport.target_room, teleport.target_region))

    region = Region(region_id, region_name, campaign_specific_names, subregions, region_paths, rooms, gates, exclusive_rooms, hidden_rooms, redirections, teleports, equivalences)
    return region


def load_regions(campaigns: dict[str, Campaign], paths: dict[str, RegionPaths]) -> dict[str, Region]:
    regions: dict[str, Region] = {}

    for region_id, region_paths in paths.items():
        region = load_region(region_id, paths, campaigns)
        regions[region.id] = region

        for campaign_id, equivalence in VANILLA_EQUIVALENCES.items():
            if region_id in equivalence:
                region.equivalences[campaign_id] = equivalence[region_id]



    for region_id, region in regions.items():
        for gate_id, gate in region.gates.items():

            for other_region_id, other_region in regions.items():
                for other_gate_id, other_gate in other_region.gates.items():

                    if other_gate_id == gate_id and other_region_id != region_id:
                        gate.regions.add(other_region_id)

    for campaign in campaigns.values():
        campaign.create_views(regions)

    return regions

