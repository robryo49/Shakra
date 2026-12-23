from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from .centered_label import QCenteredLabel
from ...resources import RESOURCES_DIR, ASSETS_DIR


class QDetailsFrame(QFrame):
    def __init__(self, title: str = ""):
        super().__init__()
        self.setObjectName("frame")

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(8, 8, 8, 8)

        self._header = QCenteredLabel(title)
        self._header.setObjectName("vertical-list-header")
        self._header.setFont(QFont("Rodondo", 32))
        self._header.center()
        self._layout.addWidget(self._header, alignment=Qt.AlignmentFlag.AlignHCenter)

        self._image_frame = QLabel()
        self._image_frame.setObjectName("map-display")
        self._image_frame.setMinimumHeight(320)
        self._image_frame.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._layout.addWidget(self._image_frame)

        self._details = QWidget()
        self._layout.addWidget(self._details)
        self._details_layout = QVBoxLayout(self._details)

        self._layout.addStretch()

        self.set_image(Path())

    def set_image(self, path: Optional[Path]):
        path = (RESOURCES_DIR / path) if path else ASSETS_DIR / "no-map-icon.png"
        if not path.is_file():
            path = ASSETS_DIR / "no-map-icon.png"

        image = QPixmap(str(path))
        self._image_frame.setPixmap(image)

    def set_title(self, title: str):
        self._header.setText(title)

