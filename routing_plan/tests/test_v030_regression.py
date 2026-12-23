"""Regression tests for the bugs fixed in 0.3.0."""
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT.parent))

from routing_plan.core.valhalla_client import (  # noqa: E402
    ValhallaClient, _classify_error, flat_matrix, locate_results, shape_points,
)
from routing_plan.core.waypoint_loader import Waypoint  # noqa: E402

RETIRED = "https://valhalla.dhanypedia.it.com"
PUBLIC = "https://valhalla1.openstreetmap.de"


class FakeSettings(dict):
    """The part of QgsSettings that the plugin uses."""

    def value(self, key, default=None, type=None):
        return self.get(key, default)

    def setValue(self, key, value):
        self[key] = value

    def remove(self, key):
        self.pop(key, None)

    def contains(self, key):
        return key in self


@pytest.fixture
def store(monkeypatch):
    import routing_plan.core.settings as settings
    fake = FakeSettings()
    monkeypatch.setattr(settings, "_settings", lambda: fake)
    return fake


class TestMigration:
    @pytest.mark.parametrize("before,engine,endpoint", [
        ({}, "nusaroad", PUBLIC),
        ({"endpoint_valhalla": RETIRED}, "nusaroad", PUBLIC),
        ({"endpoint_valhalla": RETIRED + "/", "engine": "valhalla"}, "valhalla", PUBLIC),
        ({"engine": "osrm"}, "osrm", PUBLIC),
        ({"endpoint_valhalla": "http://localhost:8002"}, "valhalla", "http://localhost:8002"),
        ({"endpoint_valhalla": "http://localhost:8002", "engine": "osrm"},
         "osrm", "http://localhost:8002"),
    ])
    def test_old_settings(self, store, before, engine, endpoint):
        from routing_plan.core.settings import PREFIX, PluginSettings
        store.update({PREFIX + key: value for key, value in before.items()})
        PluginSettings.migrate()
        assert PluginSettings.get_engine() == engine
        assert PluginSettings.get_endpoint_for("valhalla") == endpoint


class TestValhallaResponses:
    def test_matrix_rows_become_one_list(self):
        nested = {"sources_to_targets": [[{"distance": 1}, {"distance": 2}], [{"distance": 3}]]}
        assert [p["distance"] for p in flat_matrix(nested)["sources_to_targets"]] == [1, 2, 3]

    def test_flat_matrix_stays_flat(self):
        flat = {"sources_to_targets": [{"distance": 1}]}
        assert flat_matrix(flat) == flat

    def test_locate_sorts_and_joins_both_directions(self):
        def edge(way_id, distance):
            return {
                "correlated_lat": -6.2, "correlated_lon": 106.8, "distance": distance,
                "edge_info": {"way_id": way_id, "names": [f"Way {way_id}"]},
                "edge": {"classification": {"classification": "primary"}},
            }
        response = [{"edges": [edge(1, 30), edge(2, 5), edge(2, 5), edge(3, 50)]}]
        results = locate_results(response, 2)["results"]
        assert [r["name"] for r in results] == ["Way 2", "Way 1"]
        assert results[0]["road_class"] == "primary"

    @pytest.mark.parametrize("response", [[], [{"edges": None}], [{}]])
    def test_locate_without_roads(self, response):
        assert locate_results(response, 5) == {"results": []}


class TestShape:
    EXPECTED = [{"lat": -6.2, "lon": 106.8}, {"lat": -6.1, "lon": 106.9}]

    def test_pairs_text(self):
        assert shape_points("106.8,-6.2;106.9,-6.1") == self.EXPECTED

    def test_list_is_not_changed(self):
        assert shape_points(self.EXPECTED) is self.EXPECTED

    def test_trace_route_sends_points(self, monkeypatch):
        sent = {}
        monkeypatch.setattr(
            ValhallaClient, "_do_request", lambda self, path, body: sent.update(body) or {},
        )
        ValhallaClient("http://localhost").trace_route("106.8,-6.2;106.9,-6.1")
        assert sent["shape"] == self.EXPECTED


def test_a_default_address_is_not_stored(store):
    from routing_plan.core.settings import PluginSettings
    PluginSettings.set_endpoint_for("valhalla", PUBLIC + "/")
    assert PUBLIC not in store.values()
    assert PluginSettings.get_endpoint_for("valhalla") == PUBLIC


@pytest.mark.parametrize("body", ["Too Many Requests", '{"error": "slow down"}'])
def test_rate_limit_of_a_public_server(body):
    error = _classify_error(429, body, 5)
    assert (error.kind, error.retry_after) == ("rate_limited", 5)


class TestOrder:
    POINTS = [Waypoint(lat=i, lon=i, name=str(i)) for i in range(4)]

    def _names(self, *args):
        from routing_plan.ui.main_dialog import order_waypoints
        return "".join(p.name for p in order_waypoints(self.POINTS, *args))

    def test_open_route(self):
        assert self._names(2, 0, False) == "2130"

    def test_round_trip(self):
        assert self._names(1, 0, True) == "10231"


class TestExportNames:
    RESPONSE = {"trip": {
        "locations": [{"name": "Toko A & B </script>"}, {"name": "<Gudang>"}],
        "legs": [{
            "shape": "_izlhA~rlgdF_{geC~ywl@_kwzCn`{nI", "summary": {"length": 1, "time": 60},
            "maneuvers": [{"instruction": "Belok ke Jalan A & B.", "begin_shape_index": 0,
                           "street_names": ["Jalan A & B"]}],
        }],
    }}

    def test_kml_is_valid(self, tmp_path):
        from xml.etree import ElementTree
        from routing_plan.core.exporter import export_kml
        root = ElementTree.parse(export_kml(self.RESPONSE, str(tmp_path / "r.kml"))).getroot()
        names = [e.text for e in root.iter("{http://www.opengis.net/kml/2.2}name")]
        assert "Leg 1: Toko A & B </script> → <Gudang>" in names

    def test_html_is_escaped(self, tmp_path):
        from routing_plan.core.exporter import export_html
        page = Path(export_html(self.RESPONSE, str(tmp_path / "r.html"))).read_text(encoding="utf-8")
        assert "Belok ke Jalan A &amp; B." in page
        assert "A & B </script>" not in page


def test_metadata_covers_qgis_3_and_4():
    text = (ROOT / "metadata.txt").read_text(encoding="utf-8")
    assert "\nqgisMinimumVersion=3.44\n" in text
    assert "\nqgisMaximumVersion=4.99\n" in text


def test_every_translation_key_exists():
    from routing_plan.i18n.strings import EN
    used = set()
    for path in ROOT.rglob("*.py"):
        if "tests" not in path.parts:
            used.update(re.findall(r'\btr\(\s*"([^"]+)"', path.read_text()))
    assert len(used) > 100
    assert used - set(EN) == set()


def test_every_mode_has_a_label():
    from routing_plan.core.engine import costings_for
    from routing_plan.i18n.strings import EN
    for engine in ("nusaroad", "valhalla", "osrm"):
        for mode, _ in costings_for(engine):
            assert f"mode_{mode}" in EN


def test_translations_have_the_same_fields():
    from routing_plan.i18n.strings import EN, ID

    def fields(text):
        return set(re.findall(r"{(\w+)}", text))

    assert [key for key in EN if fields(EN[key]) != fields(ID[key])] == []


def test_duration_follows_the_language():
    from routing_plan.core.maneuver_formatter import format_duration
    assert format_duration(660, "en") == "11 min"
    assert format_duration(660) == "11 menit"
