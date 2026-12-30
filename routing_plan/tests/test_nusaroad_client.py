"""NusaRoad client: request translation, key handling and error kinds."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from routing_plan.core.engine import (  # noqa: E402
    FEATURE_ENGINES, NUSAROAD_PROFILES, base_costing, costings_for,
)
from routing_plan.core.nusaroad_client import (  # noqa: E402
    NUSAROAD_DEMO_ENDPOINT, NUSAROAD_ENDPOINT, NusaRoadClient,
)
from routing_plan.core.valhalla_client import (  # noqa: E402
    ValhallaClient, ValhallaError, _classify_error,
)
from routing_plan.core.waypoint_loader import Waypoint  # noqa: E402

POINTS = [Waypoint(lat=-6.175, lon=106.827), Waypoint(lat=-6.186, lon=106.834)]


@pytest.fixture
def sent(monkeypatch):
    """Collect (path, body) instead of sending the request."""
    calls = []

    def fake(self, path, payload):
        calls.append((path, payload))
        return {"sources_to_targets": []}

    monkeypatch.setattr(ValhallaClient, "_do_request", fake)
    return calls


class TestRequests:
    def test_default_endpoint(self):
        assert NusaRoadClient(authcfg="abc1234").endpoint == NUSAROAD_ENDPOINT

    @pytest.mark.parametrize("mode", [value for value, _ in NUSAROAD_PROFILES])
    def test_every_profile_is_sent_as_profile(self, sent, mode):
        NusaRoadClient(authcfg="abc1234").route(POINTS, mode)
        path, body = sent[0]
        assert path == "/route"
        assert body["vmm"] == {"profile": mode}
        assert "costing" not in body

    @pytest.mark.parametrize("costing,profile", [
        ("auto", "car"), ("motor_scooter", "motor-scooter"),
    ])
    def test_plain_costing_becomes_a_profile(self, sent, costing, profile):
        NusaRoadClient(authcfg="abc1234").route(POINTS, costing)
        assert sent[0][1]["vmm"] == {"profile": profile}

    def test_custom_truck_size_drops_the_profile(self, sent):
        options = {"truck": {"height": 3.0}}
        NusaRoadClient(authcfg="abc1234").route(POINTS, "truck", costing_options=options)
        body = sent[0][1]
        assert body["costing"] == "truck"
        assert "vmm" not in body
        assert body["costing_options"] == options

    def test_other_options_keep_the_profile(self, sent):
        options = {"truck": {"use_tolls": 0}}
        NusaRoadClient(authcfg="abc1234").route(POINTS, "van", costing_options=options)
        body = sent[0][1]
        assert body["vmm"] == {"profile": "van"}
        assert body["costing_options"] == options

    @pytest.mark.parametrize("language, tag", [("id", "id-ID"), ("en", "en-US")])
    def test_language_is_a_full_tag(self, sent, language, tag):
        NusaRoadClient(authcfg="abc1234").route(
            POINTS, "car", directions_options={"language": language, "units": "miles"},
        )
        assert sent[0][1]["directions_options"] == {"language": tag, "units": "miles"}

    def test_time_independent_type_is_removed(self, sent):
        client = NusaRoadClient(authcfg="abc1234")
        client.route(POINTS, "car", date_time={"type": 3, "value": "2026-01-01T08:00"})
        client.route(POINTS, "car", date_time={"type": 1, "value": "2026-01-01T08:00"})
        assert "date_time" not in sent[0][1]
        assert sent[1][1]["date_time"]["type"] == 1

    def test_demo_server_without_a_key(self, sent):
        client = NusaRoadClient(endpoint=NUSAROAD_ENDPOINT)
        client.route(POINTS, "car")
        assert client.endpoint == NUSAROAD_DEMO_ENDPOINT
        assert client.authcfg == ""
        assert sent[0][1]["vmm"] == {"profile": "car"}

    def test_missing_endpoints_are_refused(self, sent):
        with pytest.raises(ValhallaError) as error:
            NusaRoadClient(authcfg="abc1234").locate([{"lat": -6.175, "lon": 106.827}])
        assert error.value.kind == "unsupported"
        assert sent == []

    def test_plate_and_tolls_go_with_the_profile(self, sent):
        rules = {"plate": "odd", "tolls": True}
        NusaRoadClient(vmm=rules).route(POINTS, "van")
        assert sent[0][1]["vmm"] == {"profile": "van", **rules}
        assert rules == {"plate": "odd", "tolls": True}

    def test_plate_and_tolls_go_with_a_custom_truck_size(self, sent):
        rules = {"plate": "even", "tolls": True, "toll_class": 3}
        NusaRoadClient(vmm=rules).route(
            POINTS, "truck", costing_options={"truck": {"height": 3.0}},
        )
        assert sent[0][1]["costing"] == "truck"
        assert sent[0][1]["vmm"] == rules

    def test_matrix_and_isochrone_send_the_departure_time(self, sent):
        client = NusaRoadClient(vmm={"plate": "odd"})
        depart = {"type": 1, "value": "2027-01-12T08:00"}
        client.matrix(POINTS, POINTS, "car", date_time=depart)
        client.isochrone({"lat": -6.2, "lon": 106.8}, "car", [{"time": 10}], date_time=depart)
        assert [body["date_time"] for _, body in sent] == [depart, depart]
        assert [body["vmm"]["plate"] for _, body in sent] == ["odd", "odd"]

    def test_fleet_body_is_sent_unchanged(self, sent):
        NusaRoadClient(authcfg="abc1234").fleet({"vehicles": [], "jobs": []})
        assert sent == [("/fleet", {"vehicles": [], "jobs": []})]

    def test_fleet_needs_a_key(self, sent):
        with pytest.raises(ValhallaError) as error:
            NusaRoadClient().fleet({"vehicles": []})
        assert error.value.kind == "needs_key"
        assert sent == []


class Reply:
    def __init__(self, **headers):
        self.headers = headers

    def rawHeader(self, name):
        return self.headers.get(name.decode().lower().replace("-", "_"), "").encode()


class TestRoadRuleHeaders:
    @pytest.mark.parametrize("rules,metres,expected", [
        ("odd-even-jakarta", "120", {"active": True, "metres": 120}),
        ("odd-even-jakarta", "", {"active": True, "metres": 0}),
        ("none", "0", {"active": False, "metres": 0}),
    ])
    def test_headers_become_road_rules(self, rules, metres, expected):
        reply = Reply(x_vmm_road_rules=rules, x_vmm_road_rules_metres=metres)
        data = NusaRoadClient(vmm={"plate": "odd"})._read_headers({}, reply)
        assert data == {"road_rules": expected}

    def test_no_plate_or_no_header_gives_nothing(self):
        reply = Reply(x_vmm_road_rules="truck-hours")
        assert NusaRoadClient(vmm={"tolls": True})._read_headers({}, reply) == {}
        assert NusaRoadClient(vmm={"plate": "odd"})._read_headers({}, Reply()) == {}


class TestErrors:
    @pytest.mark.parametrize("status,code,kind", [
        (401, "invalid_key", "auth"),
        (403, "origin_not_allowed", "auth_browser_key"),
        (403, "feature_not_allowed", "plan"),
        (400, "matrix_too_large", "too_large"),
        (413, "fleet_too_large", "fleet_too_large"),
        (422, "invalid_fleet", "invalid"),
        (502, "solver_error", "unavailable"),
        (429, "rate_limited", "rate_limited"),
        (429, "quota_exceeded", "quota"),
        (503, "upstream_unavailable", "unavailable"),
        (400, "something_new", "invalid"),
        (400, "outside_service_area", "out_of_coverage"),
        (413, "demo_limit", "demo_limit"),
        (429, "demo_quota", "demo_quota"),
        (403, "demo_feature", "demo_feature"),
        (503, "demo_unavailable", "demo_unavailable"),
    ])
    def test_nusaroad_codes(self, status, code, kind):
        body = json.dumps({"error": {"code": code, "message": "text"}})
        error = _classify_error(status, body, 7)
        assert (error.kind, error.code, error.message) == (kind, code, "text")
        assert error.retry_after == 7

    def test_html_page_from_a_gateway(self):
        assert _classify_error(502, "<html>Bad gateway</html>").kind == "unavailable"

    @pytest.mark.parametrize("error,expected", [
        (ValhallaError("rate_limited", "rate_limited", "x", retry_after=12), "12"),
        (ValhallaError("network", 1, "host not found"), "host not found"),
        (ValhallaError("invalid", 99, "bad value"), "99"),
        (ValueError("plain text"), "plain text"),
    ])
    def test_description_keeps_the_details(self, monkeypatch, error, expected):
        import routing_plan.i18n.translator as translator
        from routing_plan.core.error_text import describe_error
        monkeypatch.setattr(translator, "_instance", translator.Translator(locale="en_US"))
        assert expected in describe_error(error)

    def test_every_kind_has_text(self, monkeypatch):
        import routing_plan.i18n.translator as translator
        from routing_plan.core.error_text import _TRANSLATED_KINDS, describe_error
        monkeypatch.setattr(translator, "_instance", translator.Translator(locale="en_US"))
        for kind in _TRANSLATED_KINDS:
            assert describe_error(ValhallaError(kind, 0, "")) != f"error_{kind}"


class TestEngines:
    def test_nusaroad_only_offers_what_the_api_has(self):
        offered = {f for f, engines in FEATURE_ENGINES.items() if "nusaroad" in engines}
        assert offered == {
            "route", "isochrone", "matrix", "fleet", "match",
            "geocode", "geocode_table", "nearby",
        }

    def test_costing_behind_each_mode(self):
        assert base_costing("nusaroad", "light-truck-4t") == "truck"
        assert base_costing("osrm", "bike") == "bicycle"
        assert base_costing("valhalla", "bus") == "bus"

    def test_modes_of_nusaroad(self):
        assert costings_for("nusaroad") == NUSAROAD_PROFILES
