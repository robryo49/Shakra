import json
import re
from typing import Literal

from ..resources import THEMES_DIR


Theme = Literal[
    "bellhart",
    "bilewater",
    "citadel",
    "coral_reef",
    "deep_docks",
    "greymoor",
    "moss_grotto",
    "the_abyss"
]


class Colors:
    bg = "#110c0a"
    surface_dark = "#160f0d"
    surface = "#201714"
    surface_hover = "#30231e"
    surface_checked = "#3d2c26"
    surface_clicked = "#4a352e"
    border = "#070504"
    text = "#f2e9df"
    muted = "#b8a594"
    placeholder = "#8c7969"
    accent = "#d99b56"
    accent_hover = "#ebb778"
    accent_pressed = "#b37939"
    accent_text = "#170e07"
    danger = "#c94446"
    warning = "#dca647"
    success = "#58995b"


def load_color_theme(name: str) -> dict[str, str]:
    with open(THEMES_DIR / f"{name}.json") as f:
        color_theme = json.loads(f.read())
    return color_theme

def load_theme(name: str) -> str:
    with open(THEMES_DIR / "main_theme.qss", "r") as f:
        qss_theme = f.read()
        color_theme = load_color_theme(name)

        for found_color in re.finditer(r"@\w+", qss_theme):
            color_name = found_color.group()[1:]
            if not color_theme.get(color_name):
                print(f"Incorrect color name in the style sheet: {color_name}")

        for color, value in sorted(color_theme.items(), key=lambda c: len(c[0]), reverse=True):
            qss_theme = qss_theme.replace(f"@{color}", value)
            setattr(Colors, color, value)

    return qss_theme
