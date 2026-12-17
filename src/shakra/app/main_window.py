from PyQt6.QtWidgets import QMainWindow, QStackedWidget

from .screens import *


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Shakra")
        self.setMinimumSize(1080, 720)

        self._screens = QStackedWidget()
        self.setCentralWidget(self._screens)

        self._home_screen = HomeScreen()
        self._generation_screen = GenerationScreen()
        self._region_editor_screen = RegionEditorScreen()
        self._world_editor_screen = WorldEditorScreen()

        self._screens.addWidget(self._home_screen)
        self._screens.addWidget(self._generation_screen)
        self._screens.addWidget(self._region_editor_screen)
        self._screens.addWidget(self._world_editor_screen)

        self.open_home_screen()

    def open_home_screen(self) -> None:
        self._screens.setCurrentWidget(self._home_screen)

    def open_generation_screen(self) -> None:
        self._screens.setCurrentWidget(self._generation_screen)

    def open_region_editor_screen(self) -> None:
        self._screens.setCurrentWidget(self._region_editor_screen)

    def open_world_editor_screen(self) -> None:
        self._screens.setCurrentWidget(self._world_editor_screen)