"""Odd-even plates and toll prices: which vehicles have them, and their text."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import routing_plan.i18n.translator as translator  # noqa: E402
from routing_plan.core import road_costs  # noqa: E402
from routing_plan.core.exporter import export_geojson, export_html, export_kml  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures"

TOLLS = {
    "currency": "IDR", "class": 1, "total": 170000, "complete": True,
    "items": [
        {"section": "Tol <Dalam> Kota", "from": "Kuningan 2", "to": None, "price": 11000,
         "source": "press"},
        {"section": "Cikopo-Palimanan", "from": "Cikampek Utama", "to": "Palimanan",
         "price": 159000, "source": "official"},
    ],
    "unpriced": [],
}
PARTIAL = {**TOLLS, "complete": False, "unpriced": [
    {"section": "Cipularang", "from": None, "to": None},
    {"section": "Cipularang", "from": "Sadang", "to": None},
    {"section": None, "from": "Pasteur", "to": None},
]}


@pytest.fixture(autouse=True)
def english(monkeypatch):
    monkeypatch.setattr(translator, "_instance", translator.Translator(locale="en_US"))


@pytest.fixture
def indonesian(monkeypatch):
    monkeypatch.setattr(translator, "_instance", translator.Translator(locale="id_ID"))


@pytest.mark.parametrize("engine,mode,plate,tolls", [
    ("nusaroad", "car", True, True),
    ("nusaroad", "van", True, True),
    ("nusaroad", "light-truck-4t", True, True),
    ("nusaroad", "taxi", False, True),
    ("nusaroad", "bus", False, True),
    ("nusaroad", "motorcycle", False, False),
    ("nusaroad", "bicycle", False, False),
    ("valhalla", "auto", False, False),
    ("osrm", "car", False, False),
])
def test_vehicles_with_a_plate_and_tolls(engine, mode, plate, tolls):
    assert road_costs.offers_plate(engine, mode) is plate
    assert road_costs.offers_tolls(engine, mode) is tolls


def test_rupiah_in_english():
    assert road_costs.format_rupiah(478500) == "Rp478,500"


def test_rupiah_in_indonesian(indonesian):
    assert road_costs.format_rupiah(1478500) == "Rp1.478.500"


def test_road_rules_text():
    def text(**rules):
        return road_costs.road_rules_text({"road_rules": rules})

    assert road_costs.road_rules_text({}) == ""
    assert "does not apply" in text(active=False, metres=0)
    assert "does not use" in text(active=True, metres=0)
    assert "1,2 km" in text(active=True, metres=1234)


def test_complete_receipt():
    assert road_costs.toll_title(TOLLS) == "Toll price · Class I"
    assert road_costs.toll_total(TOLLS) == "Rp170,000"
    assert road_costs.toll_warning(TOLLS) == ""
    assert "BPJT" in road_costs.toll_source_note(TOLLS)
    assert road_costs.toll_rows(TOLLS) == [
        ("Tol <Dalam> Kota", "Kuningan 2", "Rp11,000"),
        ("Cikopo-Palimanan", "Cikampek Utama → Palimanan", "Rp159,000"),
    ]


def test_missing_price_makes_the_total_a_minimum():
    assert road_costs.toll_total(PARTIAL) == "At least Rp170,000"
    assert "Cipularang, Pasteur." in road_costs.toll_warning(PARTIAL)


@pytest.mark.parametrize("complete,expected", [(True, "No toll roads"), (False, "Price not known")])
def test_no_priced_section(complete, expected):
    tolls = {"total": 0, "complete": complete, "items": [], "unpriced": []}
    assert road_costs.toll_total(tolls) == expected
    assert road_costs.toll_rows_html(tolls) == ""


@pytest.fixture
def response():
    data = json.loads((FIXTURES / "valhalla_response_mock.json").read_text(encoding="utf-8"))
    data["trip"]["tolls"] = PARTIAL
    data["road_rules"] = {"active": True, "metres": 300}
    return data


@pytest.mark.parametrize("template", [None, "directions.html"])
def test_html_export_has_the_receipt(response, tmp_path, template):
    path = template and str(FIXTURES.parent.parent / "templates" / template)
    page = Path(export_html(response, str(tmp_path / "r.html"), path)).read_text(encoding="utf-8")
    body = page.split("<script>\nvar geojson")[0]
    assert "At least Rp170,000" in body and "Rp159,000" in body and "300 m" in body
    assert "Tol &lt;Dalam&gt; Kota" in body and "<Dalam>" not in body
    assert "$costs" not in page


def test_exports_without_tolls_have_no_empty_block(response, tmp_path):
    del response["trip"]["tolls"], response["road_rules"]
    page = Path(export_html(response, str(tmp_path / "r.html"))).read_text(encoding="utf-8")
    assert 'class="costs"' not in page and "$costs" not in page
    data = json.loads(Path(export_geojson(response, str(tmp_path / "r.json"))).read_text(encoding="utf-8"))
    assert set(data) == {"type", "features"}


def test_geojson_and_kml_have_the_tolls(response, tmp_path):
    from xml.dom import minidom

    data = json.loads(Path(export_geojson(response, str(tmp_path / "r.json"))).read_text(encoding="utf-8"))
    assert data["tolls"] == PARTIAL
    assert data["road_rules"] == {"active": True, "metres": 300}
    text = Path(export_kml(response, str(tmp_path / "r.kml"))).read_text(encoding="utf-8")
    description = minidom.parseString(text).getElementsByTagName("description")[0]
    assert "At least Rp170,000" in description.firstChild.data
