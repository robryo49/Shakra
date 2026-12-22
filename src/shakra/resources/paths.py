import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

ROOT_DIR = Path(getattr(sys, "_MEIPASS")) if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[3]

RESOURCES_DIR = ROOT_DIR / "resources"
ASSETS_DIR = RESOURCES_DIR / "assets"
FONTS_DIR = RESOURCES_DIR / "fonts"
THEMES_DIR = RESOURCES_DIR / "themes"


RAIN_WORLD_APP_ID = "312520"


def get_local_mods_folder_path(game_folder: Path):
    return game_folder / "RainWorld_Data" / "StreamingAssets" / "mods"

def get_workshop_mods_folder_path(game_folder: Path):
    return game_folder.parent.parent / "workshop" / "content" / RAIN_WORLD_APP_ID

def get_world_folder_path(game_folder: Path):
    return game_folder / "RainWorld_Data" / "StreamingAssets" / "world"

def get_mod_world_folder_path(mod_path: Path):
    return mod_path / "world"

def get_mod_slugbase_folder_path(mod_path: Path):
    return mod_path / "slugbase"

def get_mod_slugbase_timelines_folder_path(mod_path: Path):
    return mod_path / "slugbase" / "timelines"

def get_lowercase(path: Path):
    return path.with_name(path.name.lower())

def get_first(roots: list[Path], path: Path):
    for root in roots:
        if (root / path).exists():
            return root / path
        elif (root / get_lowercase(path)).exists():
            return root / get_lowercase(path)
    return None


@dataclass
class RegionPaths:
    region_id: str
    paths: list[Path]
    room_paths: list[Path]

    def get_first_path(self, path: Path) -> Optional[Path]:
        return get_first(self.paths, path)

    def get_first_room_path(self, path: Path) -> Optional[Path]:
        return get_first(self.room_paths, path)
