from pathlib import Path
from typing import cast

from PyQt6.QtWidgets import QMainWindow, QStackedWidget

from .pages import HomePage, GenerationPage, RegionEditorPage, WorldEditorPage



class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Shakra")
        self.setMinimumSize(1080, 720)

        self._pages = QStackedWidget()
        self.setCentralWidget(self._pages)

        self._home_page = HomePage()
        self._home_page.confirmButtonPressed.connect(self._home_page_confirm_button_pressed)

        self._generation_page = GenerationPage()
        self._region_editor_page = RegionEditorPage()
        self._world_editor_page = WorldEditorPage()

        self._pages.addWidget(self._home_page)
        self._pages.addWidget(self._generation_page)
        self._pages.addWidget(self._region_editor_page)
        self._pages.addWidget(self._world_editor_page)


        self.open_home_page()

    def open_home_page(self) -> None:
        self._pages.setCurrentWidget(self._home_page)

    def open_generation_page(self) -> None:
        self._pages.setCurrentWidget(self._generation_page)

    def open_region_editor_page(self) -> None:
        self._pages.setCurrentWidget(self._region_editor_page)

    def open_world_editor_page(self) -> None:
        self._pages.setCurrentWidget(self._world_editor_page)


    def _home_page_confirm_button_pressed(self):
        self.open_generation_page()
        self._generation_page.set_game_folder_path(cast(Path, self._home_page.get_game_folder_path()))
        self._generation_page.set_mods(self._home_page.get_enabled_mods())
