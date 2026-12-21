from pathlib import Path

from .paths import RegionPaths
from .readers import read_region_display_name_file, read_region_properties_file, read_region_world_file, \
    read_region_equivalences_file, read_region_meta_properties_file
from ..core import Room, Shelter, Gate, ExclusiveRoom, HiddenRoom, Redirection, Region, Campaign

CAMPAIGN_REGIONS = {
    "Yellow": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "OE", "VS"),
    "White": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "OE", "VS"),
    "Red": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "VS"),
    "Inv": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "VS"),
    "Gourmand": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "OE", "VS"),
    "Artificer": ("SU", "HI", "DS", "GW", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "VS", "LM", "LC"),
    "Rivulet":	("SU", "HI", "DS", "GW", "SL", "SH", "UW", "CC", "SI", "LF", "SB", "MS", "VS", "RM"),
    "Spear":	("SU", "HI", "DS", "GW", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "VS", "LM", "DM"),
    "Saint":	("CC", "GW", "HI", "LF", "SB", "SI", "SL", "SU", "VS", "MS", "HR", "CL", "UG"),
    "Watcher":     ("HI", "SU", "CC", "SH", "LF", "WARF", "WBLA", "WARD", "WRFA", "WTDB", "WARC", "WVWB", "WARE",
                    "WMPA", "WPGA", "WRRA", "WARB", "WSKD", "WPTA", "WSKC", "WSKB", "WARG", "WSKA", "WTDA", "WRFB",
                    "WVWA", "WARA", "WRSA", "WAUA", "WHIR", "WSUR", "WDSR", "WGWR", "WSSR", "WORA")
}

VANILLA_REGIONS = {
    'SI', 'GW', 'WTDA', 'WBLA', 'MS', 'DS', 'WPTA', 'WARF', 'WARD', 'UW', 'SH', 'OE', 'LM', 'VS',
    'SL', 'CL', 'WORA', 'WARG', 'WDSR', 'HI', 'HR', 'WRSA', 'UG', 'DM', 'WARE', 'WSKC', 'WARA',
    'WSUR', 'WRFA', 'RM', 'LC', 'WRFB', 'WPGA', 'WHIR', 'WTDB', 'SU', 'WMPA', 'WRRA', 'WARB',
    'WSKB', 'WSKA', 'WVWB', 'LF', 'WSKD', 'WAUA', 'WSSR', 'SB', 'CC', 'WVWA', 'WARC', 'SS', 'WGWR'
}


VANILLA_EQUIVALENCES = {
    "Artificer": {"LM": "SL"},
    "Spear": {"LM": "SL"},
    "Rivulet": {"RM": "SS"},
    "Saint": {"CL": "SH", "UG": "DS"}
}


def load_region(region_id: str, paths: dict[str, RegionPaths], campaigns: dict[str, Campaign]) -> Region:
    region_paths = paths[region_id]

    display_name_path = region_paths.get_first_path(Path("DisplayName.txt"))
    properties_path = region_paths.get_first_path(Path("Properties.txt"))
    world_xx_path = region_paths.get_first_path(Path(f"world_{region_id.upper()}.txt"))

    equivalences_path = region_paths.get_first_path(Path(f"Equivalences.txt"))
    meta_properties_path = region_paths.get_first_path(Path("MetaProperties.txt"))

    region_name = read_region_display_name_file(display_name_path)

    subregions, broken_shelters = read_region_properties_file(properties_path)

    equivalences: dict[str, str] = read_region_equivalences_file(equivalences_path) if equivalences_path else {}
    region_campaigns: set[str] = read_region_meta_properties_file(meta_properties_path, list(campaigns.keys())) if meta_properties_path else set()

    for campaign_id in region_campaigns:
        if campaign := campaigns.get(campaign_id, None):
            campaign.region_ids.append(region_id)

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

    for campaigns, *values in conditional_links_data:
        if values[0] == "EXCLUSIVEROOM":
            exclusive_room = ExclusiveRoom(campaigns, values[1])
            exclusive_rooms.append(exclusive_room)

        elif values[0] == "HIDEROOM":
            hidden_room = HiddenRoom(campaigns, values[1])
            hidden_rooms.append(hidden_room)

        else:
            redirection = Redirection(campaigns, values[0], int(values[1]) if values[1].isdigit() else values[1], values[2])
            redirections.append(redirection)

    return Region(region_id, region_name, subregions, region_paths, rooms, gates, exclusive_rooms, hidden_rooms, redirections, equivalences)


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

    return regions
