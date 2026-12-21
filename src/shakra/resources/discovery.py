from pathlib import Path
from typing import Callable, Optional

from .finders import is_game_folder
from .loaders import load_region, load_regions
from .paths import get_local_mods_folder_path, get_workshop_mods_folder_path, RegionPaths
from .readers import is_modinfo_file, read_modinfo, read_options_file, read_slugbase_file, is_options_file, \
    is_slugbase_file, read_region_properties_file, read_region_display_name_file, read_region_world_file, \
    is_world_state_file, read_world_state_file
from ..core import Mod, Campaign, Region, Room, Shelter, Gate, ExclusiveRoom, HiddenRoom, Redirection, ConditionalLink


DEFAULT_WORLD_STATE = (
    "SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS",
    "CC", "SI", "LF", "SB", "MS", "OE", "VS",
)

WORLD_STATE_REGIONS = {
    None: DEFAULT_WORLD_STATE,
    "White": DEFAULT_WORLD_STATE,
    "Yellow": DEFAULT_WORLD_STATE,
    "Red": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "VS"),
    "Gourmand": DEFAULT_WORLD_STATE,
    "Spear": ("SU", "HI", "DS", "GW", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "VS", "LM", "DM"),
    "Artificer": ("SU", "HI", "DS", "GW", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "VS", "LM", "LC"),
    "Rivulet": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "CC", "SI", "LF", "SB", "MS", "VS", "RM"),
    "Saint": ("CC", "GW", "HI", "LF", "SB", "SI", "SL", "SU", "VS", "MS", "HR", "CL", "UG"),
    "Inv": DEFAULT_WORLD_STATE,
    "Sofanthiel": DEFAULT_WORLD_STATE,
    "Watcher": (
        "HI", "SU", "CC", "SH", "LF", "WARF", "WBLA",
        "WARD", "WRFA", "WTDB", "WARC", "WVWB", "WARE", "WMPA", "WPGA", "WRRA", "WARB", "WSKD", "WPTA", "WSKC", "WSKB",
        "WARG", "WSKA", "WTDA", "WRFB", "WVWA", "WARA", "WRSA", "WAUA", "WHIR", "WSUR", "WDSR", "WGWR", "WSSR", "WORA"
    )
}


def is_folder(path: Path):
    return path.is_dir()

def is_file(path: Path):
    return path.is_file()

def discover_element_in_folder(folder_path: Path, validator: Callable[[Path], bool]) -> Optional[Path]:
    if folder_path.is_dir():
        return next(iter(discover_elements_in_folder(folder_path, validator)), None)
    else:
        return None

def discover_elements_in_folder(folder_path: Path, validator: Callable[[Path], bool]) -> list[Path]:
    if folder_path.is_dir():
        return list(path for path in folder_path.iterdir() if validator(path))
    else:
        return []


def is_mod_folder(path: Path) -> bool:
    return is_modinfo_file(path / "modinfo.json")

def discover_mod_folders_in_folder(path: Path):
    return discover_elements_in_folder(path, is_mod_folder)

def discover_mod_folders(local_mods_folder, workshop_mods_folder) -> list[Path]:
    return discover_mod_folders_in_folder(local_mods_folder) + discover_mod_folders_in_folder(workshop_mods_folder)

def discover_mods(game_folder: Optional[Path]) -> dict[str, Mod]:
    if not is_game_folder(game_folder) or game_folder is None:
        return {}

    mods = {}

    local_mods_folder = get_local_mods_folder_path(game_folder)
    workshop_mods_folder = get_workshop_mods_folder_path(game_folder)

    for path in discover_mod_folders(local_mods_folder, workshop_mods_folder):
        mod_id, mod_name = read_modinfo(path / "modinfo.json")
        mods[mod_id] = (Mod(mod_id, mod_name, path, False, 0))

    return mods

def discover_enabled_mods(installed_mods: dict[str, Mod], options_file) -> dict[str, Mod]:
    if not is_options_file(options_file) or options_file is None:
        return {}

    mods = {}

    mod_ids = read_options_file(options_file)
    for i, mod_id in enumerate(mod_ids):
        if mod := installed_mods.get(mod_id):
            mod.enabled = True
            mod.load_order = i
            mods[mod_id] = mod

    return mods



def is_region_folder(path: Path) -> bool:
    return (
        is_file(path / "Properties.txt") or
        is_file(path / "properties.txt") or
        is_file(path / f"world_{path.stem}.txt") or
        is_file(path / f"world_{path.stem.upper()}.txt")
    )


def discover_region_folders_in_folder(path: Path) -> list[Path]:
    return discover_elements_in_folder(path, is_region_folder)

def discover_mods_region_folders(mods: dict[str, Mod]) -> list[tuple[str, Path]]:
    folders = []
    for mod in mods.values():
        folders.extend(list(
            [(mod.id, path) for path in discover_region_folders_in_folder(mod.path / "world")]
        ))
    return folders

def discover_vanilla_region_folders(game_folder: Path):
    return discover_region_folders_in_folder(game_folder / "RainWorld_Data" / "StreamingAssets" / "world")

def discover_merged_mods_region_folders(game_folder: Path):
    return discover_region_folders_in_folder(game_folder / "RainWorld_Data" / "StreamingAssets" / "mergedmods" / "world")


def is_region_room_folder(path: Path) -> bool:
    return path.exists() and path.stem.endswith("-rooms")

def discover_region_rooms_folders_in_folder(path: Path) -> list[Path]:
    return discover_elements_in_folder(path, is_region_room_folder)

def discover_mods_region_rooms_folders(mods: dict[str, Mod]) -> list[tuple[str, Path]]:
    folders = []
    for mod in mods.values():
        folders.extend(list(
            [(mod.id, path) for path in discover_region_rooms_folders_in_folder(mod.path / "world")]
        ))
    return folders

def discover_vanilla_region_rooms_folders(game_folder: Path):
    return discover_region_rooms_folders_in_folder(game_folder / "RainWorld_Data" / "StreamingAssets" / "world")

def discover_merged_mods_region_rooms_folders(game_folder: Path):
    return discover_region_rooms_folders_in_folder(game_folder / "RainWorld_Data" / "StreamingAssets" / "mergedmods" / "world")


def update_regions_paths(region_paths: dict[str, RegionPaths], folders: list[Path]):
    for path in folders:
        region_id = path.name.upper()
        if region_id in region_paths:
            region_paths[region_id].paths.append(path)
        else:
            region_paths[region_id] = RegionPaths(region_id.upper(), [path], [])

def update_regions_rooms_paths(region_paths: dict[str, RegionPaths], folders: list[Path]):
    for path in folders:
        region_id = path.name.upper().split("-")[0]
        if region_id in region_paths:
            region_paths[region_id].room_paths.append(path)
            region_paths[region_id].room_paths.append(path.parent / "gates")
        else:
            region_paths[region_id] = RegionPaths(region_id.upper(), [], [path, path.parent / "gates"])

def get_region_paths(mods: dict[str, Mod], game_folder: Path):
    mod_region_folders: list[tuple[str, Path]] = discover_mods_region_folders(mods)
    vanilla_region_folders: list[Path] = discover_vanilla_region_folders(game_folder)
    merged_mods_region_folders = discover_merged_mods_region_folders(game_folder)

    mod_region_rooms_folders: list[tuple[str, Path]] = discover_mods_region_rooms_folders(mods)
    vanilla_region_rooms_folders: list[Path] = discover_vanilla_region_rooms_folders(game_folder)
    merged_mods_region_rooms_folders = discover_merged_mods_region_rooms_folders(game_folder)

    region_paths: dict[str, RegionPaths] = {}
    update_regions_paths(region_paths, merged_mods_region_folders)
    update_regions_rooms_paths(region_paths, merged_mods_region_rooms_folders)
    update_regions_paths(region_paths, [path for _, path in mod_region_folders])
    update_regions_rooms_paths(region_paths, [path for _, path in mod_region_rooms_folders])
    update_regions_paths(region_paths, vanilla_region_folders)
    update_regions_rooms_paths(region_paths, vanilla_region_rooms_folders)

    return region_paths

def discover_regions(campaigns: dict[str, Campaign], mods: dict[str, Mod], game_folder: Path):
    region_paths = get_region_paths(mods, game_folder)
    return load_regions(campaigns, region_paths)



def discover_slugbase_files_in_folder(path: Path):
    return discover_elements_in_folder(path, is_slugbase_file)

def discover_world_state_files_in_folder(path: Path):
    return discover_elements_in_folder(path, is_world_state_file)


def discover_vanilla_campaigns(mods: dict[str, Mod]) -> dict[str, Campaign]:
    campaigns = {}

    campaigns.update({
        "Yellow": Campaign("Yellow", "The Monk", True, "SU_C04", list(WORLD_STATE_REGIONS["Yellow"])),
        "White": Campaign("White", "The Survivor", True, "SU_C04", list(WORLD_STATE_REGIONS["White"])),
        "Red": Campaign("Red", "The Hunter", True, "LF_H01", list(WORLD_STATE_REGIONS["Red"])),
    })

    if "moreslugcats" in mods:
        campaigns.update({
            "Gourmand": Campaign("Gourmand", "The Gourmand", True, "SH_GOR02", list(WORLD_STATE_REGIONS["Gourmand"])),
            "Artificer": Campaign("Artificer", "The Artificer", True, "GW_A24", list(WORLD_STATE_REGIONS["Artificer"])),
            "Rivulet": Campaign("Rivulet", "The Rivulet", True, "DS_RIVSTART", list(WORLD_STATE_REGIONS["Rivulet"])),
            "Spear": Campaign("Spear", "The Spearmaster", True, "GATE_OE_SU", list(WORLD_STATE_REGIONS["Spear"])),
            "Saint": Campaign("Saint", "The Saint", True, "SI_SAINTINTRO", list(WORLD_STATE_REGIONS["Saint"])),
            "Inv": Campaign("Inv", "The Inv", False, "SH_E01", list(WORLD_STATE_REGIONS["Sofanthiel"])),
        })

    if "watcher" in mods:
        campaigns.update({
            "Watcher": Campaign("Watcher", "The Watcher", True, "HI_W14", list(WORLD_STATE_REGIONS["Watcher"]))
        })

    return campaigns

def discover_mod_campaigns(mods: dict[str, Mod]) -> dict[str, Campaign]:
    campaigns = {}

    world_state_regions: dict[Optional[str], tuple[str, ...]] = {}
    for world_state, regions in WORLD_STATE_REGIONS.items():
        world_state_regions[world_state] = tuple(regions)

    for mod in sorted(mods.values(), key= lambda m: m.load_order):
        for path in discover_world_state_files_in_folder(mod.path / "slugbase" / "timelines"):
            timeline_id, base = read_world_state_file(path)

            for b in base:
                if b in world_state_regions:
                    world_state_regions[timeline_id] = world_state_regions[b]
                    break

    for mod in sorted(mods.values(), key= lambda m: m.load_order):
        for path in discover_slugbase_files_in_folder(mod.path / "slugbase"):
            campaign_id, campaign_name, campaign_description, starting_room, world_state, story_regions = read_slugbase_file(path)

            regions: set[str] = set(world_state_regions.get(world_state, world_state_regions[None]))

            if story_regions is not None:
                added: set[str] = set(region for region in story_regions if not region.startswith("-"))
                removed: set[str] = set(region.removeprefix("-") for region in story_regions if region.startswith("-"))

                regions: set[str] = regions.union(added).difference(removed)

            campaign = Campaign(campaign_id, campaign_name, True, starting_room or "SU_C04", list(regions))
            campaigns[campaign_id] = campaign

    return campaigns

def discover_campaigns(mods: dict[str, Mod]) -> dict[str, Campaign]:
    vanilla_campaigns = discover_vanilla_campaigns(mods)
    mod_campaigns = discover_mod_campaigns(mods)
    campaigns = vanilla_campaigns |mod_campaigns
    return campaigns
