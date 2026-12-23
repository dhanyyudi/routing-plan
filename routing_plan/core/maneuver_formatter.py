import os

# The numbers are in the Valhalla docs: docs/docs/api/route/api-reference.md
MANEUVER_TYPE_ICON = {
    0: "straight",         # kNone
    1: "depart",           # kStart
    2: "depart",           # kStartRight
    3: "depart",           # kStartLeft
    4: "arrive",           # kDestination
    5: "arrive",           # kDestinationRight
    6: "arrive",           # kDestinationLeft
    7: "straight",         # kBecomes
    8: "straight",         # kContinue
    9: "slight_right",     # kSlightRight
    10: "turn_right",      # kRight
    11: "sharp_right",     # kSharpRight
    12: "uturn_right",     # kUturnRight
    13: "uturn_left",      # kUturnLeft
    14: "sharp_left",      # kSharpLeft
    15: "turn_left",       # kLeft
    16: "slight_left",     # kSlightLeft
    17: "straight",        # kRampStraight
    18: "ramp_right",      # kRampRight
    19: "ramp_left",       # kRampLeft
    20: "ramp_right",      # kExitRight
    21: "ramp_left",       # kExitLeft
    22: "straight",        # kStayStraight
    23: "slight_right",    # kStayRight
    24: "slight_left",     # kStayLeft
    25: "merge",           # kMerge
    26: "roundabout",      # kRoundaboutEnter
    27: "roundabout",      # kRoundaboutExit
    28: "ferry",           # kFerryEnter
    29: "ferry",           # kFerryExit
    37: "merge",           # kMergeRight
    38: "merge",           # kMergeLeft
}

MANEUVER_UNICODE = {
    "depart": "⬆",
    "arrive": "🏁",
    "straight": "⬆",
    "turn_left": "↰",
    "turn_right": "↱",
    "slight_left": "↖",
    "slight_right": "↗",
    "sharp_left": "⤺",
    "sharp_right": "⤻",
    "uturn_left": "↶",
    "uturn_right": "↷",
    "roundabout": "↺",
    "ramp_left": "↖",
    "ramp_right": "↗",
    "merge": "⤴",
    "ferry": "⛴",
}

_ICONS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icons", "maneuvers")


def icon_for_maneuver_type(maneuver_type):
    """Return the name of an SVG file in ``icons/maneuvers``."""
    return MANEUVER_TYPE_ICON.get(maneuver_type, "straight")


def unicode_for_maneuver_type(maneuver_type):
    return MANEUVER_UNICODE[icon_for_maneuver_type(maneuver_type)]


def icon_path(name):
    return os.path.join(_ICONS_DIR, f"{name}.svg")


def format_distance(meters):
    if meters is None or meters < 0:
        return ""
    if meters < 10:
        return f"{int(meters)} m"
    if meters < 1000:
        return f"{int(meters)} m"
    if meters < 10000:
        km = meters / 1000
        return f"{km:.1f} km".replace(".", ",")
    km = meters / 1000
    formatted = f"{km:,.0f}".replace(",", ".")
    return f"{formatted} km"


def format_duration(seconds, lang="id"):
    if seconds is None or seconds < 0:
        return ""
    second, minute, hour, hour_short = (
        ("s", "min", "h", "h") if lang == "en" else ("detik", "menit", "jam", "j")
    )
    if seconds < 60:
        return f"{int(seconds)} {second}"
    if seconds < 3600:
        minutes = int(seconds // 60)
        return f"{minutes} {minute}"
    hours = seconds // 3600
    minutes = int((seconds % 3600) // 60)
    if minutes == 0:
        return f"{int(hours)} {hour}"
    return f"{int(hours)} {hour_short} {minutes} m"


def format_total_summary(response, lang="id"):
    summary = response.get("trip", {}).get("summary", {})
    units = response.get("trip", {}).get("units", "kilometers")
    length = summary.get("length", 0)
    time_s = summary.get("time", 0)
    if units == "miles":
        length_m = length * 1609.34
    else:
        length_m = length * 1000
    return {
        "distance": format_distance(length_m),
        "duration": format_duration(time_s, lang),
        "length_km": round(length, 2),
        "time_min": round(time_s / 60, 1),
    }
