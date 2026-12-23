"""Translate English Valhalla instructions into Indonesian.

New Valhalla servers write Indonesian instructions themselves, and this module
does not change them. Older servers and the OSRM client give English ones.
The English phrases are in the Valhalla repo: locales/en-US.json
"""

import re

_WORDS = {
    "left": "kiri", "right": "kanan", "straight": "lurus",
    "northeast": "timur laut", "northwest": "barat laut",
    "southeast": "tenggara", "southwest": "barat daya",
    "north": "utara", "south": "selatan", "east": "timur", "west": "barat",
}
_SIDE = r"(left|right|straight)\b"
_COMPASS = r"((?:north|south)(?:east|west)|north|south|east|west)\b"


def _compile(rules):
    return [(re.compile(pattern), text) for pattern, text in rules]


# The first rule that matches the start of the instruction is used.
_OPENINGS = _compile([
    (rf"Drive {_COMPASS}", "Berkendara ke {0}"),
    (rf"Walk {_COMPASS}", "Berjalan ke {0}"),
    (rf"Bike {_COMPASS}", "Bersepeda ke {0}"),
    (rf"Head {_COMPASS}", "Menuju {0}"),
    (rf"Go {_COMPASS}", "Ke {0}"),
    (r"Start\b", "Mulai"),
    (r"Continue\b", "Lanjut"),
    (rf"Turn {_SIDE}", "Belok {0}"),
    (rf"Bear {_SIDE}", "Serong {0}"),
    (rf"Slight {_SIDE}", "Sedikit {0}"),
    (rf"(?:Make a sharp|Sharp) {_SIDE}", "Belok tajam {0}"),
    (rf"(?:Keep|Stay) {_SIDE}", "Tetap {0}"),
    (rf"Make a {_SIDE} U-turn", "Putar balik ke {0}"),
    (r"Make a U-turn", "Putar balik"),
    (rf"Merge {_SIDE}", "Bergabung {0}"),
    (r"Merge\b", "Bergabung"),
    (r"Take (?:the )?exit\b", "Ambil jalan keluar"),
    (r"Take the (.+?) exit\b", "Ambil jalan keluar {0}"),
    (r"Take the ramp\b", "Ambil ramp"),
    (r"Take the (.+?) ramp\b", "Ambil ramp {0}"),
    (r"Take the elevator\b", "Naik lift"),
    (r"Take the escalator\b", "Naik eskalator"),
    (r"Take the stairs\b", "Lewat tangga"),
    (r"Take the [Ff]erry\b", "Naik feri"),
    (r"Take the (.+?) Ferry\b", "Naik feri {0}"),
    (r"Take the\b", "Naik"),
    (r"Enter the roundabout\b", "Masuk bundaran"),
    (r"Exit the roundabout\b", "Keluar bundaran"),
    (r"Enter the building\b", "Masuk gedung"),
    (r"Exit the building\b", "Keluar gedung"),
    (r"Enter\b", "Masuk ke"),
    (r"You have arrived at your destination\b", "Anda telah tiba di tujuan"),
    (r"You have arrived at your (\d+)(?:st|nd|rd|th) destination\b",
     "Anda telah tiba di tujuan ke-{0}"),
    (r"You have arrived\b", "Anda telah tiba"),
    (rf"Your destination is on the {_SIDE}", "Tujuan Anda di sebelah {0}"),
    (rf"(.+) is on the {_SIDE}(?=\.$)", "{0} di sebelah {1}"),
    (r"(.+) becomes\b", "{0} menjadi"),
])

# After an opening, all of these are used, in this order.
_CONNECTORS = _compile([
    (r" to take the ramp\b", " untuk masuk ramp"),
    (r" to take the (.+?) ramp\b", " untuk masuk ramp {0}"),
    (r" to take exit ", " untuk ambil jalan keluar "),
    (r" to take ", " untuk masuk ke "),
    (r" to stay on ", " untuk tetap di "),
    (r" and take the (\d+)(?:st|nd|rd|th) exit\b", ", ambil jalan keluar ke-{0}"),
    (r" and take the exit\b", ", ambil jalan keluar"),
    (r", and continue on ", ", lalu lanjut di "),
    (r"\. Continue on ", ". Lanjut di "),
    (r"\. Then ", ". Lalu "),
    (r" at the fork\b", " saat jalan bercabang"),
    (rf" on the {_SIDE}", " di {0}"),
    (r" onto ", " ke "),
    (r" toward ", " ke arah "),
    (r" to ", " ke "),
    (r" at ", " di "),
    (r" on ", " di "),
    (r"\bthe walkway\b", "jalur pejalan kaki"),
    (r"\bthe cycleway\b", "jalur sepeda"),
    (r"\bthe mountain bike trail\b", "jalur sepeda gunung"),
    (r"\bthe crosswalk\b", "tempat penyeberangan"),
    (r"\bthe stairs\b", "tangga"),
    (r"\bthe bridge\b", "jembatan"),
    (r"\bthe tunnel\b", "terowongan"),
])


def _fill(template):
    return lambda match: template.format(*(_WORDS.get(g, g) for g in match.groups()))


def translate_instruction(text, lang):
    if not text or lang != "id":
        return text
    for pattern, template in _OPENINGS:
        match = pattern.match(text)
        if match:
            text = _fill(template)(match) + text[match.end():]
            break
    else:
        return text
    for pattern, template in _CONNECTORS:
        text = pattern.sub(_fill(template), text)
    return text
