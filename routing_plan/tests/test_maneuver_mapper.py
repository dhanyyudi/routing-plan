"""Tests for maneuver_mapper: OSRM step to Valhalla type and instruction."""

import pytest
from routing_plan.core.instruction_translator import translate_instruction
from routing_plan.core.maneuver_mapper import osrm_instruction, osrm_to_valhalla_type


@pytest.mark.parametrize(
    "osrm_type,modifier,expected",
    [
        ("depart", None, 1),
        ("arrive", None, 4),
        ("turn", "left", 15),
        ("turn", "right", 10),
        ("turn", "sharp left", 14),
        ("turn", "sharp right", 11),
        ("turn", "slight left", 16),
        ("turn", "slight right", 9),
        ("turn", "uturn", 13),
        ("continue", None, 8),
        ("continue", "straight", 8),
        ("continue", "left", 15),
        ("continue", "uturn", 13),
        ("new name", None, 7),
        ("notification", None, 8),
        ("merge", None, 25),
        ("merge", "slight left", 38),
        ("on ramp", "slight left", 19),
        ("on ramp", "right", 18),
        ("on ramp", "straight", 17),
        ("off ramp", "slight left", 21),
        ("off ramp", "slight right", 20),
        ("fork", "slight left", 24),
        ("fork", "right", 23),
        ("end of road", "left", 15),
        ("end of road", "right", 10),
        ("roundabout", "right", 26),
        ("rotary", None, 26),
        ("exit roundabout", "left", 27),
        ("exit rotary", None, 27),
        ("roundabout turn", "left", 15),
        ("unknown_type", None, 0),
        ("unknown_type", "left", 15),
        (" TURN ", " Left ", 15),
        ("", None, 0),
        (None, None, 0),
    ],
)
def test_osrm_to_valhalla_type(osrm_type, modifier, expected):
    assert osrm_to_valhalla_type(osrm_type, modifier) == expected


def test_uturn_goes_to_the_right_where_traffic_drives_on_the_left():
    assert osrm_to_valhalla_type("turn", "uturn", "left") == 12


@pytest.mark.parametrize("maneuver,street,english,indonesian", [
    ({"type": "depart", "bearing_after": 317}, "",
     "Go northwest.", "Ke barat laut."),
    ({"type": "depart", "bearing_after": 359}, "Jalan A",
     "Go north on Jalan A.", "Ke utara di Jalan A."),
    ({"type": "depart"}, "", "Start.", "Mulai."),
    ({"type": "turn", "modifier": "left"}, "Jalan A",
     "Turn left onto Jalan A.", "Belok kiri ke Jalan A."),
    ({"type": "turn", "modifier": "uturn"}, "",
     "Make a U-turn.", "Putar balik."),
    ({"type": "continue", "modifier": "right"}, "Jalan A",
     "Turn right to stay on Jalan A.", "Belok kanan untuk tetap di Jalan A."),
    ({"type": "new name", "modifier": "straight"}, "Jalan A",
     "Continue on Jalan A.", "Lanjut di Jalan A."),
    ({"type": "off ramp", "modifier": "slight left"}, "Jalan A",
     "Take the exit on the left onto Jalan A.", "Ambil jalan keluar di kiri ke Jalan A."),
    ({"type": "roundabout", "exit": 2}, "Jalan A",
     "Enter the roundabout and take the 2nd exit onto Jalan A.",
     "Masuk bundaran, ambil jalan keluar ke-2 ke Jalan A."),
    ({"type": "roundabout", "exit": 11}, "",
     "Enter the roundabout and take the 11th exit.",
     "Masuk bundaran, ambil jalan keluar ke-11."),
    ({"type": "roundabout"}, "Bundaran HI", "Enter the roundabout.", "Masuk bundaran."),
    ({"type": "arrive"}, "Jalan A",
     "You have arrived at your destination.", "Anda telah tiba di tujuan."),
])
def test_instruction(maneuver, street, english, indonesian):
    number = osrm_to_valhalla_type(maneuver["type"], maneuver.get("modifier"))
    text = osrm_instruction({"maneuver": maneuver}, number, street)
    assert text == english
    assert translate_instruction(text, "id") == indonesian


@pytest.mark.parametrize("number", [*range(1, 28), 37, 38])
@pytest.mark.parametrize("street", ["", "X"])
def test_every_instruction_has_a_translation(number, street):
    text = osrm_instruction({"maneuver": {}}, number, street)
    translated = translate_instruction(text, "id")
    assert translated != text
    assert " onto " not in translated


@pytest.mark.parametrize("english, indonesian", [
    ("Keep left to stay on Jalan A.", "Tetap kiri untuk tetap di Jalan A."),
    ("Keep right to take Jalan A.", "Tetap kanan untuk masuk ke Jalan A."),
    ("Keep right at the fork.", "Tetap kanan saat jalan bercabang."),
    ("Take the exit.", "Ambil jalan keluar."),
    ("Drive northwest on Jalan A. Continue on Jalan B.",
     "Berkendara ke barat laut di Jalan A. Lanjut di Jalan B."),
    ("Bike east on the cycleway.", "Bersepeda ke timur di jalur sepeda."),
    ("Take exit 12 on the left toward Bogor.", "Ambil jalan keluar 12 di kiri ke arah Bogor."),
    ("Turn right to take the Jagorawi ramp.", "Belok kanan untuk masuk ramp Jagorawi."),
    ("Enter Bundaran HI and take the 3rd exit onto Jalan A.",
     "Masuk ke Bundaran HI, ambil jalan keluar ke-3 ke Jalan A."),
    ("Monas is on the left.", "Monas di sebelah kiri."),
    ("Jalan A becomes Jalan B.", "Jalan A menjadi Jalan B."),
])
def test_english_from_an_older_valhalla_server(english, indonesian):
    assert translate_instruction(english, "id") == indonesian


@pytest.mark.parametrize("text", [
    "Berkendara ke arah selatan.",
    "Tetap di jalur kanan saat jalan bercabang.",
    "Masuk ke bundaran dan ambil jalur keluar kedua ke Jalan Mohammad Husni Thamrin.",
])
def test_indonesian_from_the_server_stays(text):
    assert translate_instruction(text, "id") == text
