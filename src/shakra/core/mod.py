from dataclasses import dataclass
from pathlib import Path


@dataclass
class Mod:
    id: str
    name: str
    path: Path
    enabled: bool
    load_order: int

    def __repr__(self) -> str:
        return self.name

    def __hash__(self) -> int:
        return hash(self.id)

