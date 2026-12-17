import json
import re

from shakra.resources.paths import THEMES_DIR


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

        for color, value in color_theme.items():
            qss_theme = qss_theme.replace(f"@{color}", value)
    print(qss_theme)
    return qss_theme
