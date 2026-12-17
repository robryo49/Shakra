from dataclasses import asdict, dataclass
from string import Template

from PyQt6.QtGui import QColor, QPalette
from PyQt6.QtWidgets import QApplication


@dataclass(frozen=True)
class Colors:
    bg: str = "#1a1a1c"
    surface: str = "#2f2f2f"
    surface_hover: str = "#3d3834"
    border: str = "#0a080b"
    text: str = "#efeae6"
    muted: str = "#b0a59a"
    placeholder: str = "#98867d"
    accent: str = "#a98164"
    accent_hover: str = "#f6c38f"
    accent_pressed: str = "#9c735c"
    accent_text: str = "#161210"
    danger: str = "#bf3e4a"
    warning: str = "#cf9f48"
    success: str = "#539142"


QSS = Template("""
QMainWindow, QDialog { background: $bg; }
""")


def build_palette(c: Colors) -> QPalette:
    p = QPalette()
    palette = {
        QPalette.ColorRole.Window: QColor(c.bg),
        QPalette.ColorRole.WindowText: QColor(c.text),
        QPalette.ColorRole.Base: QColor(c.surface),
        QPalette.ColorRole.AlternateBase: QColor(c.bg),
        QPalette.ColorRole.Text: QColor(c.text),
        QPalette.ColorRole.Button: QColor(c.surface),
        QPalette.ColorRole.ButtonText: QColor(c.text),
        QPalette.ColorRole.Highlight: QColor(c.accent),
        QPalette.ColorRole.HighlightedText: QColor(c.accent_text),
        QPalette.ColorRole.ToolTipBase: QColor(c.surface),
        QPalette.ColorRole.ToolTipText: QColor(c.text),
        QPalette.ColorRole.PlaceholderText: QColor(c.placeholder),
        QPalette.ColorRole.Link: QColor(c.accent),
        QPalette.ColorRole.LinkVisited: QColor(c.accent_pressed),
    }

    for role, color in palette.items():
        p.setColor(role, color)

    for role in (
        QPalette.ColorRole.WindowText,
        QPalette.ColorRole.Text,
        QPalette.ColorRole.ButtonText,
    ):
        p.setColor(QPalette.ColorGroup.Disabled, role, QColor(c.muted))

    p.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Base, QColor(c.bg))
    p.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Button, QColor(c.surface))

    return p


def apply_theme(app: QApplication, colors: Colors = Colors()) -> None:
    app.setStyle("Fusion")
    app.setPalette(build_palette(colors))
    app.setStyleSheet(QSS.substitute(asdict(colors)))
