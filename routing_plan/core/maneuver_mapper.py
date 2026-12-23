"""Turn an OSRM step into a Valhalla maneuver type and an instruction.

OSRM sends only a type, a direction and a street name, so the text of the
instruction is made here. It uses the English sentences of Valhalla, which
``instruction_translator.translate_instruction`` can translate.

This module has no Qt or QGIS dependencies, so plain pytest can test it.
"""

from __future__ import annotations

from typing import Any

_TURNS = {
    "slight right": 9,
    "right": 10,
    "sharp right": 11,
    "uturn": 13,
    "sharp left": 14,
    "left": 15,
    "slight left": 16,
}

# {OSRM type: {OSRM modifier: Valhalla type}}. "" is for all other modifiers.
_MAPPING: dict[str, dict[str, int]] = {
    "depart": {"": 1},
    "arrive": {"": 4},
    "turn": {**_TURNS, "straight": 8, "": 0},
    "end of road": {**_TURNS, "": 8},
    "roundabout turn": {**_TURNS, "": 8},
    # The road keeps its name, but it can turn.
    "continue": {**_TURNS, "": 8},
    "new name": {"": 7},
    "notification": {"": 8},
    "merge": {
        "slight right": 37, "right": 37, "sharp right": 37,
        "slight left": 38, "left": 38, "sharp left": 38,
        "": 25,
    },
    "on ramp": {
        "slight right": 18, "right": 18, "sharp right": 18,
        "slight left": 19, "left": 19, "sharp left": 19,
        "": 17,
    },
    "off ramp": {
        "slight left": 21, "left": 21, "sharp left": 21,
        "": 20,
    },
    "fork": {
        "slight right": 23, "right": 23, "sharp right": 23,
        "slight left": 24, "left": 24, "sharp left": 24,
        "": 22,
    },
    "roundabout": {"": 26},
    "rotary": {"": 26},
    "exit roundabout": {"": 27},
    "exit rotary": {"": 27},
}


def osrm_to_valhalla_type(
    osrm_type: str | None, modifier: str | None, driving_side: str = "right",
) -> int:
    """Return the Valhalla maneuver type of an OSRM ``type`` and ``modifier``.

    OSRM can add types without notice. An unknown type is used as a turn.
    """
    row = _MAPPING.get((osrm_type or "").strip().lower(), _MAPPING["turn"])
    value = row.get((modifier or "").strip().lower(), row[""])
    if value == 13 and driving_side == "left":
        return 12  # where traffic drives on the left, a U-turn goes to the right
    return value


# ── instructions ──────────────────────────────────────────────────

# {Valhalla type: (text, word before the street name)}
_SENTENCES: dict[int, tuple[str, str]] = {
    9: ("Bear right", "onto"),
    10: ("Turn right", "onto"),
    11: ("Sharp right", "onto"),
    # No side: the OSRM demo server has the wrong driving side for Indonesia.
    12: ("Make a U-turn", "onto"),
    13: ("Make a U-turn", "onto"),
    14: ("Sharp left", "onto"),
    15: ("Turn left", "onto"),
    16: ("Bear left", "onto"),
    17: ("Take the ramp", "onto"),
    18: ("Take the ramp on the right", "onto"),
    19: ("Take the ramp on the left", "onto"),
    20: ("Take the exit on the right", "onto"),
    21: ("Take the exit on the left", "onto"),
    23: ("Keep right", "onto"),
    24: ("Keep left", "onto"),
    25: ("Merge", "onto"),
    26: ("Enter the roundabout", "onto"),
    27: ("Exit the roundabout", "onto"),
    37: ("Merge right", "onto"),
    38: ("Merge left", "onto"),
}

_COMPASS = (
    "north", "northeast", "east", "southeast",
    "south", "southwest", "west", "northwest",
)


def _ordinal(number: int) -> str:
    if number % 100 in (11, 12, 13):
        return f"{number}th"
    return str(number) + {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")


def osrm_instruction(step: dict[str, Any], valhalla_type: int, street: str) -> str:
    """Return the English instruction for an OSRM route ``step``."""
    maneuver = step.get("maneuver", {})
    if valhalla_type == 4:
        return "You have arrived at your destination."

    text, word = _SENTENCES.get(valhalla_type, ("Continue", "on"))
    if valhalla_type == 1:
        bearing = maneuver.get("bearing_after")
        text = "Start" if bearing is None else f"Go {_COMPASS[round(bearing / 45) % 8]}"
        word = "on"
    elif valhalla_type == 26:
        if maneuver.get("exit"):
            text += f" and take the {_ordinal(maneuver['exit'])} exit"
        else:
            return f"{text}."  # the route ends on the roundabout
    elif maneuver.get("type") == "continue" and valhalla_type in (10, 15):
        word = "to stay on"
    return f"{text} {word} {street}." if street else f"{text}."
