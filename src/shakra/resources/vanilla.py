from typing import Literal

from ..core import RoomTeleportConnection

ALL_CAMPAIGNS: Literal["ALL_CAMPAIGNS"] = "ALL_CAMPAIGNS"

DEFAULT_WORLD_STATE = (
    "SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS",
    "CC", "SI", "LF", "SB", "MS", "OE", "VS",
)

WORLD_STATE_REGIONS = {
    None: DEFAULT_WORLD_STATE,
    "White": DEFAULT_WORLD_STATE,
    "Yellow": DEFAULT_WORLD_STATE,
    "Red": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "MS", "VS"),
    "Gourmand": DEFAULT_WORLD_STATE,
    "Spear": ("SU", "HI", "DS", "GW", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "VS", "LM", "DM"),
    "Artificer": ("SU", "HI", "DS", "GW", "SH", "UW", "SS", "CC", "SI", "LF", "SB", "VS", "LM", "LC"),
    "Rivulet": ("SU", "HI", "DS", "GW", "SL", "SH", "UW", "CC", "SI", "LF", "SB", "MS", "VS", "RM"),
    "Saint": ("CC", "GW", "HI", "LF", "SB", "SI", "SL", "SU", "VS", "MS", "HR", "CL", "UG"),
    "Inv": DEFAULT_WORLD_STATE,
    "Sofanthiel": DEFAULT_WORLD_STATE,
    "Watcher": (
        "HI", "SU", "CC", "SH", "LF", "WARF", "WBLA",
        "WARD", "WRFA", "WTDB", "WARC", "WVWB", "WARE", "WMPA", "WPGA", "WRRA", "WARB", "WSKD", "WPTA", "WSKC", "WSKB",
        "WARG", "WSKA", "WTDA", "WRFB", "WVWA", "WARA", "WRSA", "WAUA", "WHIR", "WSUR", "WDSR", "WGWR", "WSSR", "WORA"
    )
}

VANILLA_EQUIVALENCES = {
    "Artificer": {"LM": "SL"},
    "Spear": {"LM": "SL"},
    "Rivulet": {"RM": "SS"},
    "Saint": {"CL": "SH", "UG": "DS"}
}

TELEPORTS = (
    RoomTeleportConnection(["Saint"], "SB_E05SAINT", "SB", "HR_C01", "HR"),
    RoomTeleportConnection([ALL_CAMPAIGNS], "OE_CAVE03", "OE", "OE_PUMP01", "OE"),
)
