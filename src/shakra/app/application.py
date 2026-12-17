from typing import Literal

from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFontDatabase

from .main_window import MainWindow
from .theme import load_theme
from shakra.resources.paths import FONTS_DIR


class App(QApplication):
    def __init__(self, sys_args):
        super().__init__(sys_args)

        QFontDatabase.addApplicationFont(str(FONTS_DIR / "Rodondo.otf"))

        self.set_theme("bellhart")

        self.window = MainWindow()
        self.window.show()

    def set_theme(self, name: Literal["bellhart"]):
        self.setStyleSheet(load_theme(name))

