from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QLabel

from shakra.resources import ASSETS_DIR


class QImageLabel(QLabel):
    def __init__(self, path: Path | str, size: Optional[tuple[int, int]] = None, keep_aspect_ratio: bool = True, smooth_transform: bool = True):
        super().__init__()

        self._pixmap = QPixmap(str(ASSETS_DIR / path))
        self.setPixmap(self._pixmap)

        if size:
            self.set_size(size, keep_aspect_ratio, smooth_transform)

    def set_size(self, size: tuple[int, int], keep_aspect_ratio: bool = True, smooth_transform: bool = True):
        scaled = self._pixmap.scaled(
            *size,
            Qt.AspectRatioMode.KeepAspectRatio if keep_aspect_ratio else Qt.AspectRatioMode.IgnoreAspectRatio,
            Qt.TransformationMode.SmoothTransformation if smooth_transform else Qt.TransformationMode.FastTransformation
        )
        self.setPixmap(scaled)
        self.setFixedSize(*size)
