import os
from pathlib import Path

from .paths import RAIN_WORLD_APP_ID


def steam_root_candidates() -> list[Path]:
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


def game_folder_candidates() -> list[Path]:
    candidates = []
    for root in steam_root_candidates():
        candidates.append(root / "steamapps" / "common" / "Rain World")
        candidates.append(root / "SteamApps" / "common" / "Rain World")
    return candidates


def options_file_candidates() -> list[Path]:
    home = Path.home()
    xdg_config = Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config")

    candidates = [
        home / "AppData" / "LocalLow" / "Videocult" / "Rain World" / "options",
        xdg_config / "unity3d" / "Videocult" / "Rain World" / "options"
    ]

    for game_folder in game_folder_candidates():
        steam_root = game_folder.parent.parent
        root = steam_root.parent
        candidates.append(steam_root / "compatdata" / RAIN_WORLD_APP_ID / "pfx" / "drive_c" / "users" /"steamuser" / "AppData" / "LocalLow" / "Videocult" / "Rain World" / "options")
        candidates.append(root / "steam" / "drive_c" / "users" /"crossover" / "AppData" / "LocalLow" / "Videocult" / "Rain World" / "options")

    return candidates

