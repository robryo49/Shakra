import html
import os
from pathlib import Path
from typing import Optional, Callable


RAIN_WORLD_APP_ID = "312520"
OPTIONS_FILE_MARKER = "EnabledMods<optB>"


def is_folder(path: Path):
    return path.is_dir()

def is_game_folder(path: Path) -> bool:
    return is_folder(path / "RainWorld_Data" / "StreamingAssets")

def is_options_file(path: Path) -> bool:
    path = Path(path)
    if not path.is_file():
        return False
    try:
        text = html.unescape(path.read_text(encoding="utf-8-sig", errors="ignore"))
    except OSError:
        return False
    return OPTIONS_FILE_MARKER in text


def find_valid_path(paths: list[Path], validator: Callable[[Path], bool] = is_folder) -> Optional[Path]:
    for path in paths:
        try:
            candidate = Path(path).expanduser()
            if validator(candidate):
                return candidate.resolve()
        except OSError:
            continue

    return None


def _steam_roots_candidates() -> list[Path]:
    home = Path.home()
    roots = [
        home / ".steam" / "steam",
        home / ".steam" / "root",
        home / ".steam" / "debian-installation",
        home / ".local" / "share" / "Steam",
        home / ".var" / "app" / "com.valvesoftware.Steam" / ".local" / "share" / "Steam",
        home / "snap" / "steam" / "common" / ".local" / "share" / "Steam",
        home / "Library" / "Application Support" / "Steam",
        ]
    for variable in ("ProgramFiles(x86)", "ProgramFiles"):
        program_files = os.environ.get(variable)
        if program_files:
            roots.append(Path(program_files) / "Steam")
    return roots

def _game_folder_candidates() -> list[Path]:
    candidates = []
    for root in _steam_roots_candidates():
        candidates.append(root / "steamapps" / "common" / "Rain World")
        candidates.append(root / "SteamApps" / "common" / "Rain World")
    return candidates

def _option_file_candidates(game_folder: Optional[Path] = None) -> list[Path]:
    home = Path.home()
    xdg_config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")

    candidates = []
    if game_folder is not None:
        steamapps = game_folder.parents[1]
        source_path = steamapps.parent
        options_path = Path("AppData") / "LocalLow" / "Videocult" / "Rain World" / "options"
        #candidates.append(steamapps / "compatdata" / RAIN_WORLD_APP_ID / "pfx" / "drive_c" / "users" /"steamuser" / options_path)
        candidates.append(source_path / "steam" / "drive_c" / "users" /"crossover" / options_path)

    candidates.append(home / "AppData" / "LocalLow" / "Videocult" / "Rain World" / "options")
    candidates.append(xdg_config / "unity3d" / "Videocult" / "Rain World" / "options")

    return candidates



def find_game_folder() -> Optional[Path]:
    return find_valid_path(_game_folder_candidates(), is_game_folder)

def find_options_file(game_folder: Optional[Path] = None) -> Optional[Path]:
    return find_valid_path(_option_file_candidates(game_folder), is_options_file)

def find_game_workshop_mods_folder(game_folder: Path):
    return find_valid_path([game_folder.parents[1] / "workshop" / "content" / RAIN_WORLD_APP_ID])

def find_game_local_mods_folder(game_folder: Path):
    return find_valid_path([game_folder / "RainWorld_Data" / "StreamingAssets" / "mods"])
