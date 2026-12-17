import sys

from .application import App
from .main_window import MainWindow



def main() -> None:
    app = App(sys.argv)
    app.exec()


__all__ = [
    "main",
    "App", "MainWindow"
]

