import html
import json
from pathlib import Path
from typing import cast, Optional

import json_repair


def read_json(text: str):
    return cast(dict, json_repair.loads(text))


def read_options_file(path: Path) -> list[str]:
    """
    reads options
    :param path: path to "options"
    :return: list of enabled mod ids
    """
    try:
        raw = html.unescape(path.read_text(encoding="utf-8-sig"))
    except OSError:
        return []

    key = "EnabledMods<optB>"
    start = raw.find(key)

    if start == -1:
        return []

    start += len(key)
    end = raw.find("<optA>", start)
    if end == -1:
        end = len(raw)

    mod_ids = [mod_id for mod_id in raw[start:end].split("<optC>") if mod_id]

    return mod_ids

def read_modinfo(path: Path) -> tuple[str, str]:
    """
    reads modinfo.json
    :param path: path to "modifo.json"
    :return: mod_id, mod_name
    """
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return path.parent.stem, path.parent.stem

    try:
        data = read_json(text)
        mod_id = data["id"]
        mod_name = data["name"]

        return mod_id, mod_name

    except json.JSONDecodeError:
         return path.parent.stem, path.parent.stem

def read_campaign_slugbase_file(path: Path):
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return None, None, None, None, None, None

    try:
        data = read_json(text)
        campaign_id: Optional[str] = data.get("id")
        campaign_name: Optional[str] = data.get("name", campaign_id)
        campaign_description: Optional[str] = data.get("description", None)

        features = data.get("features", {})
        start_room: Optional[str] = features.get("start_room", None)
        world_state: Optional[str] = features.get("world_state", None)
        story_regions: Optional[list[str]] = features.get("story_regions", [])

        return campaign_id, campaign_name, campaign_description, start_room, world_state, story_regions

    except json.JSONDecodeError:
        return None, None, None, None, None, None

def read_region_properties_file(path: Optional[Path]):
    """
    reads properties.txt
    :param path: path to xx/properties.txt
    :return: subregions: list[subregion name], broken_shelters: list[tuple[slugcat, room]]
    """
    subregions: list[str] = []
    broken_shelters: list[tuple[str, str]] = []

    if path is None:
        return subregions, broken_shelters
    if not path.exists():
        path = path.parent / path.name.lower()
    if not path.exists():
        return subregions, broken_shelters


    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return subregions, broken_shelters
    lines = text.splitlines()

    for line in lines:
        fields = line.split(": ")
        property_name = fields[0]
        if property_name == "Subregion":
            subregions.append(fields[1])
        elif property_name == "Broken Shelters":
            broken_shelters.append((fields[1], fields[2]))

    return subregions, broken_shelters

def read_region_display_name_file(path: Optional[Path]):
    """
    reads displayname.txt
    :param path: path to xx/displayname.txt
    :return: name: str
    """
    if path is None:
        return None
    if not path.exists():
        path = path.parent / path.name.lower()
    if not path.exists():
        return path.parent.name

    try:
        return path.read_text(encoding="utf-8-sig").removesuffix("\n")
    except OSError:
        return path.parent.name

def read_region_map_file(path: Optional[Path]):

    rooms = {}
    connections = []

    if path is None:
        return rooms, connections
    if not path.exists():
        path = path.parent / path.name.lower()
    if not path.exists():
        return rooms, connections

    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return rooms, connections
    lines = text.splitlines()

    for line in lines:
        fields = line.split(": ")
        property_name = fields[0]
        if property_name == "Connection":
            connections.append(fields[1].split(","))
        else:
            rooms[property_name] = tuple(fields[1].split("><")[:6])
    return rooms, connections

def read_region_equivalences_file(path: Optional[Path]) -> dict[str, str]:
    result: dict[str, str] = {}

    if path is None:
        return result
    if not path.exists():
        path = path.parent / path.name.lower()
    if not path.exists():
        return result

    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return result

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue
        for entry in line.split(","):
            entry = entry.strip()
            if "-" not in entry:
                continue
            base, slugcat = entry.rsplit("-", 1)
            result[slugcat.strip()] = base.strip().upper()
    return result

def read_region_meta_properties_file(path: Optional[Path], campaigns: list[str]) -> set[str]:
    """
    reads MetaProperties.txt
    :param path: path to xx/MetaProperties.txt
    :param campaigns: list of campaign ids to expand "all" and "X-" lines
    :return: set of campaign ids the region is in
    """
    result: set[str] = set()

    if path is None:
        return result
    if not path.exists():
        path = path.parent / path.name.lower()
    if not path.exists():
        return result

    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return set(campaigns)

    lookup = {c.lower(): c for c in campaigns}

    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("//"):
            continue

        if " : " in line:
            names, kind = line.split(" : ", 1)
        else:
            names, kind = "", line

        kind = kind.strip().lower()
        if kind not in ("story", "optional"):
            continue

        tokens = [n.strip() for n in names.split(",") if n.strip()]
        excluded = {lookup.get(t[2:].strip().lower()) for t in tokens if t[:2].lower() == "x-"}
        included = {lookup.get(t.lower()) for t in tokens if t[:2].lower() != "x-"}

        selected = included if included else set(campaigns)
        camp = {c for c in selected if c is not None} - {c for c in excluded if c is not None}
        result |= camp

    return result

def read_region_world_file(path: Optional[Path]) -> tuple[dict[str, tuple], list[tuple]]:
    rooms_connections = {}
    conditional_links = []

    if path is None:
        return rooms_connections, conditional_links
    if not path.exists():
        path = path.parent / path.name.lower()
    if not path.exists():
        return rooms_connections, conditional_links

    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return rooms_connections, conditional_links

    lines = text.splitlines()

    try:
        start = lines.index("ROOMS")+1
        end = lines.index("END ROOMS")

        for i in range(start, end):
            line = lines[i]
            if not line.strip() or line.startswith("//"):
                continue
            if line.startswith("{"):
                line = line.split("}")[-1]

            fields = line.split(":")

            room = fields[0].strip()
            connected_rooms = []  if len(fields) < 2 else fields[1].split(",")
            room_tags = [] if len(fields) < 3 else fields[2].split(",")

            rooms_connections[room] = (list(r.strip() for r in connected_rooms), list(t.strip() for t in room_tags))

    except ValueError:
        pass

    try:
        start = lines.index("CONDITIONAL LINKS")+1
        end = lines.index("END CONDITIONAL LINKS")

        for i in range(start, end):
            line = lines[i]
            if not line.strip() or line.startswith("//"):
                continue

            fields = line.split(" : ")
            campaigns = fields[0].split(",")
            conditional_links.append([campaigns, *fields[1:]])


    except ValueError:
        pass


    return rooms_connections, conditional_links

def read_world_state_file(path: Path) -> tuple[Optional[str], list[Optional[str]]]:
    """
    reads a SlugBase timeline file (slugbase/timelines/xx.json)
    :param path: path to the timeline json file
    :return: timeline id, base timeline ids
    """
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return None, []

    try:
        data = read_json(text)
    except json.JSONDecodeError:
        return None, []

    world_state_id = data.get("id")
    base = data.get("base", [])
    if isinstance(base, str):
        base = [base]
    if not isinstance(base, list):
        base = []

    return world_state_id, [entry for entry in base if isinstance(entry, str)]

