from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QFrame, QHBoxLayout, QPushButton, QLabel, QSizePolicy, QFileDialog

from ..widgets import QImageLabel, QCenteredLabel, QPathSelector
from ...resources import (
    find_game_folder, is_game_folder, is_options_file, find_options_file, find_game_local_mods_folder,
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

        self._feedback_label = self._create_feedback_label()
        self._layout.addWidget(self._feedback_label, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._locate_options_file_button = self._create_locate_options_file_button()
        self._locate_options_file_button.clicked.connect(self._ask_options_path)
        self._layout.addWidget(self._locate_options_file_button, alignment=Qt.AlignmentFlag.AlignHCenter)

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
    def _create_feedback_label():
        label = QLabel("No valid game installation detected, please set it manually")
        label.setObjectName("feedback-label")
        label.setMinimumWidth(500)
        label.setWordWrap(True)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)

        return label

    @staticmethod
    def _create_locate_options_file_button() -> QPushButton:
        button = QPushButton("Locate options file")
        button.setObjectName("button")
        button.setFixedSize(192, 32)
        button.setHidden(True)
        button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        return button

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

    def _detect_mods(self, path: Path, options_path: Optional[Path] = None):
        options_path = options_path or find_options_file(path)

        self._locate_options_file_button.setHidden(bool(options_path))

        local_mods_folder = find_game_local_mods_folder(path)
        workshop_mods_folder = find_game_workshop_mods_folder(path)
        self._mods = scan_mods(local_mods_folder, workshop_mods_folder, options_path)

        return 0 if options_path else 1

    def _ask_options_path(self):
        path = QFileDialog.getOpenFileName(self, "Locate the Rain World options file", str(self._path_selector.path()))[0]
        if game_folder := self._path_selector.path():
            self._path_set(game_folder, Path(path))

    def _path_set(self, path: Path, options_path: Optional[Path] = None):
        if is_game_folder(path):
            self._detect_mods(path, options_path)

            self._confirm_button.setEnabled(True)
            self._confirm_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

            enabled = len(list(mod for mod in self._mods if mod.enabled))
            installed = len(self._mods)

            if is_options_file(path):
                self._feedback_label.setText(f"Game installation valid, {installed} mods installed ({enabled} enabled)")
                self._locate_options_file_button.setHidden(True)
            else:
                self._feedback_label.setText(f"Game installation valid, {installed} mods installed ({enabled} enabled) \n The options file wasn't found")
                self._locate_options_file_button.setHidden(False)

        else:
            self._confirm_button.setEnabled(False)
            self._confirm_button.setCursor(QCursor(Qt.CursorShape.ArrowCursor))
            self._feedback_label.setText("Selected folder isn't a valid game installation")

