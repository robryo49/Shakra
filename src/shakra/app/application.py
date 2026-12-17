from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFontDatabase

from .main_window import MainWindow
from .theme import apply_theme
from ..paths import FONTS_DIR


class App(QApplication):
    def __init__(self, sys_args):
        super().__init__(sys_args)

        QFontDatabase.addApplicationFont(str(FONTS_DIR / "Rodondo.otf"))

        apply_theme(self)

        self.window = MainWindow()
        self.window.show()
