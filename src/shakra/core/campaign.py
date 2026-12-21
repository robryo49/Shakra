from dataclasses import dataclass


@dataclass
class Campaign:
    id: str
    name: str
    playable: bool
    starting_room: str
    region_ids: list[str]
    generated: bool = False

    def __hash__(self) -> int:
        return hash(self.id)

