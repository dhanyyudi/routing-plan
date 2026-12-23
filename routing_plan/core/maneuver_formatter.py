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


# ── Client-side Indonesian translation ──────────────────────────
# Valhalla server doesn't support 'id' locale. We translate English
# instructions to Indonesian client-side using regex patterns.

_TRANSLATION_RULES = [
    (r"^Turn left onto ", "Belok kiri ke "),
    (r"^Turn right onto ", "Belok kanan ke "),
    (r"^Turn left to stay on ", "Belok kiri untuk tetap di "),
    (r"^Turn right to stay on ", "Belok kanan untuk tetap di "),
    (r"^Turn left\.", "Belok kiri."),
    (r"^Turn right\.", "Belok kanan."),
    (r"^Turn left", "Belok kiri"),
    (r"^Turn right", "Belok kanan"),
    (r"^Bear left onto ", "Serong kiri ke "),
    (r"^Bear right onto ", "Serong kanan ke "),
    (r"^Bear left\.", "Serong kiri."),
    (r"^Bear right\.", "Serong kanan."),
    (r"^Bear left", "Serong kiri"),
    (r"^Bear right", "Serong kanan"),
    (r"^Sharp left onto ", "Belok tajam kiri ke "),
    (r"^Sharp right onto ", "Belok tajam kanan ke "),
    (r"^Sharp left\.", "Belok tajam kiri."),
    (r"^Sharp right\.", "Belok tajam kanan."),
    (r"^Sharp left", "Belok tajam kiri"),
    (r"^Sharp right", "Belok tajam kanan"),
    (r"^Slight left onto ", "Sedikit kiri ke "),
    (r"^Slight right onto ", "Sedikit kanan ke "),
    (r"^Slight left\.", "Sedikit kiri."),
    (r"^Slight right\.", "Sedikit kanan."),
    (r"^Slight left", "Sedikit kiri"),
    (r"^Slight right", "Sedikit kanan"),
    (r"^Continue on ", "Lanjut di "),
    (r"^Continue\.", "Lanjut."),
    (r"^Continue", "Lanjut"),
    (r"^Keep left onto ", "Tetap kiri ke "),
    (r"^Keep right onto ", "Tetap kanan ke "),
    (r"^Keep left\.", "Tetap kiri."),
    (r"^Keep right\.", "Tetap kanan."),
    (r"^Keep left", "Tetap kiri"),
    (r"^Keep right", "Tetap kanan"),
    (r"^Merge left onto ", "Bergabung kiri ke "),
    (r"^Merge right onto ", "Bergabung kanan ke "),
    (r"^Merge onto ", "Bergabung ke "),
    (r"^Merge left\.", "Bergabung kiri."),
    (r"^Merge right\.", "Bergabung kanan."),
    (r"^Merge\.", "Bergabung."),
    (r"^Merge", "Bergabung"),
    (r"^Take the ramp on the right onto ", "Ambil ramp kanan ke "),
    (r"^Take the ramp on the left onto ", "Ambil ramp kiri ke "),
    (r"^Take the ramp on the right\.", "Ambil ramp di kanan."),
    (r"^Take the ramp on the left\.", "Ambil ramp di kiri."),
    (r"^Take the ramp onto ", "Ambil ramp ke "),
    (r"^Take the ramp\.", "Ambil ramp."),
    (r"^Take the ramp", "Ambil ramp"),
    (r"^Take the exit on the right onto ", "Ambil jalan keluar kanan ke "),
    (r"^Take the exit on the left onto ", "Ambil jalan keluar kiri ke "),
    (r"^Take the exit on the right", "Ambil jalan keluar di kanan"),
    (r"^Take the exit on the left", "Ambil jalan keluar di kiri"),
    (r"^Make a U-turn onto ", "Putar balik ke "),
    (r"^Make a U-turn", "Putar balik"),
    (r"^Make a right U-turn onto ", "Putar balik ke kanan ke "),
    (r"^Make a left U-turn onto ", "Putar balik ke kiri ke "),
    (r"^Make a right U-turn", "Putar balik ke kanan"),
    (r"^Make a left U-turn", "Putar balik ke kiri"),
    (r"^Enter the roundabout and take the (\d+)(?:st|nd|rd|th) exit onto ",
     r"Masuk bundaran, ambil jalan keluar ke-\1 ke "),
    (r"^Enter the roundabout and take the (\d+)(?:st|nd|rd|th) exit",
     r"Masuk bundaran, ambil jalan keluar ke-\1"),
    (r"^Enter the roundabout\.", "Masuk bundaran."),
    (r"^Enter the roundabout", "Masuk bundaran"),
    (r"^Exit the roundabout onto ", "Keluar bundaran ke "),
    (r"^Exit the roundabout\.", "Keluar bundaran."),
    (r"^Exit the roundabout", "Keluar bundaran"),
    (r"^Take the ferry onto ", "Naik ferry ke "),
    (r"^Take the ferry\.", "Naik ferry."),
    (r"^Take the ferry", "Naik ferry"),
    (r"^You have arrived at your destination\.", "Anda telah tiba di tujuan."),
    (r"^You have arrived at your (\d+)st destination\.", "Anda telah tiba di tujuan ke-\\1."),
    (r"^You have arrived at your (\d+)nd destination\.", "Anda telah tiba di tujuan ke-\\1."),
    (r"^You have arrived at your (\d+)rd destination\.", "Anda telah tiba di tujuan ke-\\1."),
    (r"^You have arrived at your (\d+)th destination\.", "Anda telah tiba di tujuan ke-\\1."),
    (r"^You have arrived\.", "Anda telah tiba."),
    (r"^You will arrive", "Anda akan tiba"),
    (r"^Arrive at your destination\.", "Tiba di tujuan."),
    (r"\. Then ", ". Lalu "),
    (r"^You have arrived at ", "Anda telah tiba di "),
    (r"^Head ", "Menuju "),
    (r"^Start on ", "Mulai di "),
    (r"^Start\.", "Mulai."),
    (r"^Go north onto ", "Ke utara ke "),
    (r"^Go south onto ", "Ke selatan ke "),
    (r"^Go east onto ", "Ke timur ke "),
    (r"^Go west onto ", "Ke barat ke "),
    (r"^Go northwest onto ", "Ke barat laut ke "),
    (r"^Go northeast onto ", "Ke timur laut ke "),
    (r"^Go southwest onto ", "Ke barat daya ke "),
    (r"^Go southeast onto ", "Ke tenggara ke "),
    (r"^Go north on ", "Ke utara di "),
    (r"^Go south on ", "Ke selatan di "),
    (r"^Go east on ", "Ke timur di "),
    (r"^Go west on ", "Ke barat di "),
    (r"^Go northwest on ", "Ke barat laut di "),
    (r"^Go northeast on ", "Ke timur laut di "),
    (r"^Go southwest on ", "Ke barat daya di "),
    (r"^Go southeast on ", "Ke tenggara di "),
    (r"^Go north\.", "Ke utara."),
    (r"^Go south\.", "Ke selatan."),
    (r"^Go east\.", "Ke timur."),
    (r"^Go west\.", "Ke barat."),
    (r"^Go northwest", "Ke barat laut"),
    (r"^Go northeast", "Ke timur laut"),
    (r"^Go southwest", "Ke barat daya"),
    (r"^Go southeast", "Ke tenggara"),
    (r"^Go north", "Ke utara"),
    (r"^Go south", "Ke selatan"),
    (r"^Go east", "Ke timur"),
    (r"^Go west", "Ke barat"),
    (r"^Drive north onto ", "Berkendara utara ke "),
    (r"^Drive south onto ", "Berkendara selatan ke "),
    (r"^Drive east onto ", "Berkendara timur ke "),
    (r"^Drive west onto ", "Berkendara barat ke "),
    (r"^Drive northwest onto ", "Berkendara barat laut ke "),
    (r"^Drive northeast onto ", "Berkendara timur laut ke "),
    (r"^Drive southwest onto ", "Berkendara barat daya ke "),
    (r"^Drive southeast onto ", "Berkendara tenggara ke "),
    (r"^Drive north on ", "Berkendara utara di "),
    (r"^Drive south on ", "Berkendara selatan di "),
    (r"^Drive east on ", "Berkendara timur di "),
    (r"^Drive west on ", "Berkendara barat di "),
    (r"^Drive northwest on ", "Berkendara barat laut di "),
    (r"^Drive northeast on ", "Berkendara timur laut di "),
    (r"^Drive southwest on ", "Berkendara barat daya di "),
    (r"^Drive southeast on ", "Berkendara tenggara di "),
    (r"^Drive north\.", "Berkendara ke utara."),
    (r"^Drive south\.", "Berkendara ke selatan."),
    (r"^Drive east\.", "Berkendara ke timur."),
    (r"^Drive west\.", "Berkendara ke barat."),
    (r"^Drive northwest", "Berkendara ke barat laut"),
    (r"^Drive northeast", "Berkendara ke timur laut"),
    (r"^Drive southwest", "Berkendara ke barat daya"),
    (r"^Drive southeast", "Berkendara ke tenggara"),
    (r"^Drive north", "Berkendara ke utara"),
    (r"^Drive south", "Berkendara ke selatan"),
    (r"^Drive east", "Berkendara ke timur"),
    (r"^Drive west", "Berkendara ke barat"),
    (r"^Walk north onto ", "Jalan utara ke "),
    (r"^Walk south onto ", "Jalan selatan ke "),
    (r"^Walk east onto ", "Jalan timur ke "),
    (r"^Walk west onto ", "Jalan barat ke "),
    (r"^Walk north on ", "Jalan utara di "),
    (r"^Walk south on ", "Jalan selatan di "),
    (r"^Walk east on ", "Jalan timur di "),
    (r"^Walk west on ", "Jalan barat di "),
    (r"^Walk north\.", "Jalan ke utara."),
    (r"^Walk south\.", "Jalan ke selatan."),
    (r"^Walk east\.", "Jalan ke timur."),
    (r"^Walk west\.", "Jalan ke barat."),
    (r"^Walk northwest", "Jalan ke barat laut"),
    (r"^Walk northeast", "Jalan ke timur laut"),
    (r"^Walk southwest", "Jalan ke barat daya"),
    (r"^Walk southeast", "Jalan ke tenggara"),
    (r"^Walk north", "Jalan ke utara"),
    (r"^Walk south", "Jalan ke selatan"),
    (r"^Walk east", "Jalan ke timur"),
    (r"^Walk west", "Jalan ke barat"),
]


def translate_instruction(text, lang):
    if not text or lang != "id":
        return text
    import re
    result = text
    for pattern, replacement in _TRANSLATION_RULES:
        result = re.sub(pattern, replacement, result)
        if result != text:
            break
    return result
