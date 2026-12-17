from typing import Optional

from PyQt6 import QtGui
from PyQt6.QtWidgets import QLabel, QWidget


class QCenteredLabel(QLabel):
    def __init__(self, text: str, parent: Optional[QWidget] = None):
        super().__init__(text, parent)

    def center(self):
        cap_height = self.fontMetrics().capHeight()
        height = self.fontMetrics().height()
        diff = height - cap_height

        self.setContentsMargins(0, 0, 0, diff//2)
