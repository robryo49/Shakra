from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QFrame, QHBoxLayout, QPushButton, QLabel

from shakra.resources.readers import Mod
from ..widgets import QImageLabel, QCenteredLabel, QPathSelector
from ...resources import (
    find_game_folder, is_game_folder, find_options_file, find_game_local_mods_folder,
    find_game_workshop_mods_folder, scan_mods
)


class HomePage(QWidget):
    gameFolderConfirmed = pyqtSignal(Path, arguments=[])

    def __init__(self):
        super().__init__()

        self._layout = QVBoxLayout(self)

        self._logo_frame = self._create_logo_frame()
        self._layout.addWidget(self._logo_frame, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._path_selector = self._create_path_selector()
        self._path_selector.pathChanged.connect(self._path_set)
        self._layout.addWidget(self._path_selector, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._feedback_label = QLabel("No valid game installation detected, please set it manually")
        self._feedback_label.setObjectName("feedback-label")
        self._feedback_label.setFixedHeight(20)
        self._layout.addWidget(self._feedback_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._confirm_button = self._create_confirm_button()
        self._confirm_button.clicked.connect(lambda: self.gameFolderConfirmed.emit(self._path_selector.path()))
        self._layout.addWidget(self._confirm_button, alignment=Qt.AlignmentFlag.AlignHCenter)

        QTimer.singleShot(0, self._autodetect_game_folder)

        self._mods = []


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
    def _create_path_selector() -> QPathSelector:
        selector = QPathSelector()
        selector.setFixedWidth(946)

        return selector

    @staticmethod
    def _create_confirm_button() -> QPushButton:
        button = QPushButton("Confirm")
        button.setObjectName("button")
        button.setFixedSize(256, 64)
        button.setEnabled(False)

        return button

    def mods(self):
        return self._mods

    def _autodetect_game_folder(self):
        path = find_game_folder()

        if not path:
            return

        self._path_selector.set_path(path)

    def _detect_mods(self, path: Path):
        options_path = find_options_file(path)

        local_mods_folder = find_game_local_mods_folder(path)
        workshop_mods_folder = find_game_workshop_mods_folder(path)
        self._mods = scan_mods(local_mods_folder, workshop_mods_folder, options_path)

    def _path_set(self, path: Path):
        if is_game_folder(path):
            self._detect_mods(path)

            self._confirm_button.setEnabled(True)
            self._confirm_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

            enabled = len(list(mod for mod in self._mods if mod.enabled))
            installed = len(self._mods)

            self._feedback_label.setText(f"Game installation valid, {installed} mods installed ({enabled} enabled)")
        else:
            self._confirm_button.setEnabled(False)
            self._confirm_button.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
            self._feedback_label.setText("Selected folder isn't a valid game installation")

