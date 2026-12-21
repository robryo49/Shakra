import html
from pathlib import Path
from typing import Callable, Optional

from .candidates import game_folder_candidates, options_file_candidates


OPTIONS_FILE_MARKER = "EnabledMods<optB>"


def exists(path: Path) -> bool:
    return path.exists()

def evaluate_candidates(generator: Callable[[], list[Path]], evaluation_function: Callable[[Path], bool] = exists) -> Optional[Path]:
    for path in generator():
        try:
            candidate = Path(path).expanduser()
            if evaluation_function(candidate):
                return candidate.resolve()
        except OSError:
            continue
    return None


def is_game_folder(path: Optional[Path]) -> bool:
    if path is None:
        return False
    return (path / "RainWorld_Data" / "StreamingAssets").is_dir()

def find_game_folder() -> Optional[Path]:
    return evaluate_candidates(game_folder_candidates, is_game_folder)


def is_options_file(path: Optional[Path]) -> bool:
    if path is None:
        return False
    path = Path(path)
    if not path.is_file():
        return False
    try:
        text = html.unescape(path.read_text(encoding="utf-8-sig", errors="ignore"))
    except OSError:
        return False
    return OPTIONS_FILE_MARKER in text

def find_options_file() -> Optional[Path]:
    return evaluate_candidates(options_file_candidates, is_options_file)

