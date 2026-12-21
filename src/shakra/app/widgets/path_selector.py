from pathlib import Path
from typing import Optional

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QFrame, QHBoxLayout, QLabel, QLineEdit, QPushButton, QFileDialog

from ...resources import is_game_folder


class QPathSelector(QFrame):
    pathChanged = pyqtSignal(Path, arguments=[])

    def __init__(self, title: str):
        super().__init__()
        self.setFixedHeight(64)
        self.setObjectName("frame")

        self._title = title

        self._layout = QHBoxLayout(self)
        self._layout.setContentsMargins(20, 8, 8, 8)

        self._label = QLabel(f"{self._title} :")
        self._label.setObjectName("text")
        self._layout.addWidget(self._label)

        self._path_label = QLineEdit()
        self._path_label.setObjectName("path-selector")
        self._path_label.setReadOnly(True)
        self._path_label.setToolTip("")
        self._path_label.setPlaceholderText("No Path Selected")
        self._path_label.setCursor(QCursor(Qt.CursorShape.IBeamCursor))
        self._layout.addWidget(self._path_label)

        self._button = QPushButton("Change")
        self._button.setObjectName("button")
        self._button.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        self._button.setFixedSize(96, 48)
        self._button.clicked.connect(self._ask_path)
        self._layout.addWidget(self._button)

        self._path: Optional[Path] = None

    def path(self) -> Optional[Path]:
        return self._path

    def set_path(self, path: Path):
        self._path = path
        self._path_label.setText(str(path))
        self._path_label.setToolTip(str(path))

    def _ask_path(self):
        path = QFileDialog.getExistingDirectory(
            self, f"Select {self._title}", str(self._path) if self._path else "", QFileDialog.Option.ShowDirsOnly
        )

        if path:
            self.set_path(Path(path))
            self.pathChanged.emit(path)

