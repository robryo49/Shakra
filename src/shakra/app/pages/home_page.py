from pathlib import Path

from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtGui import QFont, QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QFrame, QHBoxLayout, QPushButton

from shakra.resources import is_game_folder
from ..widgets import QImageLabel, QCenteredLabel, QPathSelector
from ...resources import find_game_folder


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

        self._confirm_button = self._create_confirm_button()
        self._confirm_button.clicked.connect(lambda: self.gameFolderConfirmed.emit(self._path_selector.path()))
        self._layout.addWidget(self._confirm_button, alignment=Qt.AlignmentFlag.AlignHCenter)

        QTimer.singleShot(0, self._autodetect_game_folder)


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


    def _autodetect_game_folder(self):
        path = find_game_folder()

        if not path:
            return

        self._path_selector.set_path(path)

    def _path_set(self, path: Path):
        if is_game_folder(path):
            self._confirm_button.setEnabled(True)
            self._confirm_button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        else:
            self._confirm_button.setEnabled(False)
            self._confirm_button.setCursor(QCursor(Qt.CursorShape.ArrowCursor))

