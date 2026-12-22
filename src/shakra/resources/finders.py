from pathlib import Path
from typing import Callable, Optional

from .candidates import game_folder_candidates, options_file_candidates
from .validators import is_options_file, is_game_folder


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


def find_game_folder() -> Optional[Path]:
    return evaluate_candidates(game_folder_candidates, is_game_folder)

def find_options_file() -> Optional[Path]:
    return evaluate_candidates(options_file_candidates, is_options_file)

