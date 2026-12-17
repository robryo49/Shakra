from dataclasses import dataclass
from os import listdir
from pathlib import Path
from typing import Literal

import json
import re
import html


@dataclass
class Mod:
    id: str
    name: str
    path: Path
    source: Literal["workshop", "local"]
    enabled: bool = False

@dataclass
class Campaign:
    id: str
    name: str
    playable: bool = True
    mod_id: str | None = None


MOD_ID_PATTERN = re.compile(r'"id"\s*:\s*"([^"]+)"')
MOD_NAME_PATTERN = re.compile(r'"name"\s*:\s*"([^"]+)"')


def read_mod_info(folder: Path) -> dict | None:
    mod_info = folder / "modinfo.json"
    if not mod_info.is_file():
        return None
    try:
        text = mod_info.read_text(encoding="utf-8-sig")
    except OSError:
        return None

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    id_match = MOD_ID_PATTERN.search(text)
    if id_match is None:
        return None
    name_match = MOD_NAME_PATTERN.search(text)
    return {
        "id": id_match.group(1),
        "name": name_match.group(1) if name_match else id_match.group(1)
    }


def read_campaign_info(path: Path) -> dict | None:
    try:
        text = path.read_text(encoding="utf-8-sig")
    except OSError:
        return None

    try:
        data = json.loads(text)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass

    id_match = MOD_ID_PATTERN.search(text)
    if id_match is None:
        return None
    name_match = MOD_NAME_PATTERN.search(text)
    return {
        "id": id_match.group(1),
        "name": name_match.group(1) if name_match else id_match.group(1),
    }


def read_enabled_mods(options_file: Path | None) -> list[str]:
    if options_file is None:
        return []
    try:
        raw = html.unescape(options_file.read_text(encoding="utf-8-sig"))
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

    return [mod_id for mod_id in raw[start:end].split("<optC>") if mod_id]


def scan_mod_folder(base: Path | None, source: Literal["workshop", "local"]) -> dict[str, Mod]:
    mods: dict[str, Mod] = {}
    if base is None or not base.is_dir():
        return mods
    for folder in base.iterdir():
        if not folder.is_dir():
            continue
        info = read_mod_info(folder)
        if info is None or "id" not in info:
            continue
        mod_id = info["id"]
        mods[mod_id] = Mod(mod_id, info.get("name", mod_id), folder, source)
    return mods


def scan_mods(local_mods_folder: Path, workshop_folder: Path | None, options_file: Path | None,) -> list[Mod]:
    installed = scan_mod_folder(workshop_folder, "workshop") | scan_mod_folder(local_mods_folder, "local")

    enabled = set(read_enabled_mods(options_file))
    for mod_id, mod in installed.items():
        mod.enabled = mod_id in enabled

    return list(installed.values())


def scan_mod_for_campaigns(mod: Mod) -> list[Campaign]:
    campaigns: list[Campaign] = []
    slugbase_path = mod.path / "slugbase"

    if not slugbase_path.is_dir():
        return campaigns

    seen_ids: set[str] = set()

    for folder in (slugbase_path, slugbase_path / "characters"):
        if not folder.is_dir():
            continue

        for file in sorted(folder.glob("*.json")):
            info = read_campaign_info(file)
            if info is None:
                continue

            campaign_id = info.get("id")
            if not isinstance(campaign_id, str) or not campaign_id:
                continue
            if campaign_id in seen_ids:
                continue

            seen_ids.add(campaign_id)

            name = info.get("name")
            if not isinstance(name, str) or not name:
                name = campaign_id

            campaigns.append(Campaign(campaign_id, name, mod.enabled, mod.id))

    return campaigns


def scan_vanilla_campaigns(mods: list[Mod]) -> list[Campaign]:
    installed = {mod.id: mod for mod in mods}

    campaigns = [
        Campaign("Survivor", "The Survivor"),
        Campaign("Monk", "The Monk"),
        Campaign("Hunter", "The Hunter"),
        Campaign("Night", "Nightcat", False),
    ]

    if "moreslugcats" in installed:
        playable = installed["moreslugcats"].enabled
        campaigns.append(Campaign("Gourmand", "The Gourmand", playable, "moreslugcats"))
        campaigns.append(Campaign("Artificer", "The Artificer", playable, "moreslugcats"))
        campaigns.append(Campaign("Rivulet", "The Rivulet", playable, "moreslugcats"))
        campaigns.append(Campaign("Spearmaster", "The Spearmaster", playable, "moreslugcats"))
        campaigns.append(Campaign("Saint", "The Saint", playable, "moreslugcats"))
        campaigns.append(Campaign("Inv", "Inv", False, "moreslugcats"))

    if "watcher" in installed:
        campaigns.append(Campaign("Watcher", "The Watcher", installed["watcher"].enabled, "watcher"))

    return campaigns


def scan_campaigns(mods: list[Mod]) -> list[Campaign]:
    campaigns = scan_vanilla_campaigns(mods)
    for mod in mods:
        campaigns.extend(scan_mod_for_campaigns(mod))

    return campaigns
