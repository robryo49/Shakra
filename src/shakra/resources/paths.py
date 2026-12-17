import sys
from pathlib import Path

ROOT_DIR = Path(getattr(sys, "_MEIPASS")) if getattr(sys, "frozen", False) else Path(__file__).resolve().parents[3]

RESOURCES_DIR = ROOT_DIR / "resources"
ASSETS_DIR = RESOURCES_DIR / "assets"
FONTS_DIR = RESOURCES_DIR / "fonts"
THEMES_DIR = RESOURCES_DIR / "themes"

