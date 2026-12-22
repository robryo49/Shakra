from pathlib import Path
from typing import Optional, Any

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QFrame, QHBoxLayout, QPushButton, QLabel, QSizePolicy

from ..widgets import QImageLabel, QCenteredLabel, QPathSelector
from ...core import Mod
from ...resources import (
    find_game_folder, is_game_folder, find_options_file,
    discover_mods, discover_enabled_mods
)


class HomePage(QWidget):
    confirmButtonPressed = pyqtSignal(arguments=[])

    def __init__(self):
        super().__init__()

        self._layout = QVBoxLayout(self)

        self._logo_frame = self._create_logo_frame()
        self._layout.addWidget(self._logo_frame, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._selectors = QVBoxLayout()
        self._selectors.setSpacing(16)
        self._layout.addLayout(self._selectors)

        self._game_folder_selector = self._create_path_selector("Game Folder")
        self._game_folder_selector.pathChanged.connect(self._game_folder_changed)
        self._selectors.addWidget(self._game_folder_selector, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._options_file_selector = self._create_path_selector("Options File")
        self._options_file_selector.pathChanged.connect(self._options_file_changed)
        self._selectors.addWidget(self._options_file_selector, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._feedback_labels = QVBoxLayout()
        self._feedback_labels.setSpacing(16)
        self._layout.addLayout(self._feedback_labels)

        self._game_folder_feedback_label = self._create_feedback_label()
        self._feedback_labels.addWidget(self._game_folder_feedback_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        self._options_file_feedback_label = self._create_feedback_label()
        self._feedback_labels.addWidget(self._options_file_feedback_label, alignment=Qt.AlignmentFlag.AlignHCenter)
        self._mods_feedback_label = self._create_feedback_label()
        self._feedback_labels.addWidget(self._mods_feedback_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._confirm_button = self._create_confirm_button()
        self._confirm_button.clicked.connect(self.confirmButtonPressed)
        self._layout.addWidget(self._confirm_button, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._game_folder: Optional[Path] = None
        self._options_file: Optional[Path] = None
        self._mods: dict[str, Mod] = {}
        self._enabled_mods = {}

        QTimer.singleShot(0, self._on_startup)

    @staticmethod
    def _create_logo_frame() -> QFrame:
        frame = QFrame()
        frame.setObjectName("frame")
        frame.setFixedSize(450, 128)

        layout = QHBoxLayout(frame)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(16)

        layout.addStretch()

        icon = QImageLabel("shakra-icon.png", (96, 96))
        layout.addWidget(icon)

        label = QCenteredLabel("SHAKRA")
        font = QFont("Rodondo")
        font.setPixelSize(96)
        label.setFont(font)
        label.center()
        layout.addWidget(label)

        layout.addStretch()

        return frame

    @staticmethod
    def _create_path_selector(name: str) -> QPathSelector:
        selector = QPathSelector(name)
        selector.setFixedWidth(946)

        return selector

    @staticmethod
    def _create_feedback_label() -> QLabel:
        label = QLabel()
        label.setObjectName("feedback-label")
        label.setMinimumWidth(500)
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)

        return label

    @staticmethod
    def _create_confirm_button() -> QPushButton:
        button = QPushButton("Confirm")
        button.setObjectName("button")
        button.setFixedSize(256, 64)
        button.setEnabled(False)
        button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        return button


    def get_game_folder_path(self) -> Optional[Path]:
        return self._game_folder

    def get_options_file_path(self) -> Optional[Path]:
        return self._options_file

    def get_mods(self) -> dict[str, Mod]:
        return self._mods

    def get_enabled_mods(self) -> dict[Any, Any]:
        return self._enabled_mods


    def _set_game_folder_feedback(self, text: str) -> None:
        self._game_folder_feedback_label.setText(text)

    def _set_options_file_feedback(self, text: str) -> None:
        self._options_file_feedback_label.setText(text)

    def _set_mods_feedback(self, installed: int, enabled: int) -> None:
        self._mods_feedback_label.setText(f"{installed} mods installed ({enabled} enabled)")


    def _find_game_folder(self) -> None:
        if path := find_game_folder():
            self._game_folder = path
            self._game_folder_selector.set_path(path)
            self._set_game_folder_feedback("Game folder detected automatically")
        else:
            self._set_game_folder_feedback("Game folder not detected, please set it manually")
        self._update_confirm_button()
        self._discover_installed_mods()

    def _find_options_file(self) -> None:
        if path := find_options_file():
            self._options_file = path
            self._options_file_selector.set_path(path)
            self._set_options_file_feedback("Options file detected automatically")
        else:
            self._set_options_file_feedback("Options file not detected, please set it manually")
        self._update_confirm_button()
        self._discover_enabled_mods()


    def _game_folder_changed(self, game_folder: Path):
        self._game_folder = game_folder
        self._discover_installed_mods()

    def _options_file_changed(self, options_file: Path):
        self._options_file = options_file
        self._discover_enabled_mods()


    def _update_confirm_button(self) -> None:
        if not is_game_folder(self._game_folder):
            self._confirm_button.setEnabled(False)
        else:
            self._confirm_button.setEnabled(True)


    def _discover_installed_mods(self) -> None:
        self._mods = discover_mods(self._game_folder)
        self._set_mods_feedback(len(self._mods), 0)

    def _discover_enabled_mods(self) -> None:
        self._enabled_mods = discover_enabled_mods(self._mods, self._options_file)
        self._set_mods_feedback(len(self._mods), len(self._enabled_mods))


    def _on_startup(self) -> None:
        self._find_game_folder()
        self._find_options_file()
