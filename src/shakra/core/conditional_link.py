from dataclasses import dataclass


@dataclass
class ConditionalLink:
    campaigns: list[str]


@dataclass
class ExclusiveRoom(ConditionalLink):
    room_id: str


@dataclass
class HiddenRoom(ConditionalLink):
    room_id: str


@dataclass
class Redirection(ConditionalLink):
    source: str
    old: str | int
    new: str
