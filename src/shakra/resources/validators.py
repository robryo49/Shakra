import html
from pathlib import Path
from typing import Optional


def is_folder(path: Optional[Path]):
    return path is not None and path.is_dir()

def is_file(path: Optional[Path]):
    return path is not None and path.is_file()


def is_modinfo_file(path: Path):
    return is_file(path) and path.name == "modinfo.json"

def is_slugbase_file(path: Path):
    return is_file(path) and path.suffix == ".json"

def is_options_file(path: Optional[Path]):
    if path is None:
        return False
    path = Path(path)
    if not is_file(path):
        return False
    try:
        text = html.unescape(path.read_text(encoding="utf-8-sig", errors="ignore"))
    except OSError:
        return False
    return "EnabledMods<optB>" in text

def is_world_state_file(path: Optional[Path]):
    return path is not None and is_file(path) and path.suffix == ".json" and path.parent.name.lower() == "timelines"

def is_mod_folder(path: Optional[Path]) -> bool:
    return path is not None and is_modinfo_file(path / "modinfo.json")

def is_region_folder(path: Path) -> bool:
    return (
            is_file(path / "Properties.txt") or
            is_file(path / "properties.txt") or
            is_file(path / f"world_{path.stem}.txt") or
            is_file(path / f"world_{path.stem.upper()}.txt")
    )

def is_region_room_folder(path: Path) -> bool:
    return is_folder(path) and path.stem.endswith("-rooms")


def is_game_folder(path: Optional[Path]) -> bool:
    if path is None:
        return False
    return (path / "RainWorld_Data" / "StreamingAssets").is_dir()
