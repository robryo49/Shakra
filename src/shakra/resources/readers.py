import html
import json
import re

from dataclasses import dataclass
from pathlib import Path
from typing import Literal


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

    def __hash__(self) -> int:
        return hash(self.id)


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