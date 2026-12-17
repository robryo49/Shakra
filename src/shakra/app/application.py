from PyQt6.QtGui import QFontDatabase
from PyQt6.QtWidgets import QApplication

from ..resources import FONTS_DIR
from .main_window import MainWindow
from .theme import load_theme, Theme


class App(QApplication):
    def __init__(self, sys_args):
        super().__init__(sys_args)

        QFontDatabase.addApplicationFont(str(FONTS_DIR / "Rodondo.otf"))

        self.set_theme("the_abyss")

        self.window = MainWindow()
        self.window.show()

    def set_theme(self, name: Theme):
        self.setStyleSheet(load_theme(name))

