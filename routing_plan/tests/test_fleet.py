"""Fleet planning: the request body and reading the answer."""
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from routing_plan.core.fleet import Vehicle, build_request, read_plan  # noqa: E402
from routing_plan.core.waypoint_loader import Waypoint  # noqa: E402

DEPOT = Waypoint(lat=-6.1836, lon=106.9093)
STOPS = [Waypoint(lat=-6.1745, lon=106.8446), Waypoint(lat=-6.1754, lon=106.8272)]
START = {"lat": -6.1836, "lon": 106.9093}
DEPART = datetime(2027, 1, 12, 8, 0)

# Shortened from the example of the NusaRoad docs.
ANSWER = {
    "summary": {"tolls": {"currency": "IDR", "total": 22000, "complete": True}},
    "unassigned": [{"id": 3}, {"id": 5, "reason": "unreachable_location"}],
    "routes": [
        {"vehicle": 3, "duration": 600, "distance": 4000, "legs": None, "tolls": None,
         "steps": [{"type": "start", "arrival": 0}, {"type": "job", "id": 6, "arrival": 600}]},
        {"vehicle": 1, "duration": 5831, "distance": 31899,
         "tolls": {"class": 1, "total": 22000, "complete": True},
         "legs": [{"shape": "_izlhA~rlgdF_{geC~ywl@"}],
         "steps": [
             {"type": "start", "arrival": 0},
             {"type": "job", "id": 2, "arrival": 1967},
             {"type": "job", "id": 1, "arrival": 3185},
             {"type": "job", "id": 4, "arrival": 5021},
             {"type": "end", "arrival": 6731},
         ]},
    ],
}


def test_request():
    body = build_request(
        DEPOT, STOPS, [Vehicle("car", 3, "odd"), Vehicle("motorcycle", 8)],
        service_s=300, depart_at="2027-01-12T08:00", tolls=True,
    )
    assert body == {
        "vehicles": [
            {"id": 1, "profile": "car", "capacity": [3], "start": START, "end": START, "plate": "odd"},
            {"id": 2, "profile": "motorcycle", "capacity": [8], "start": START, "end": START},
        ],
        "jobs": [
            {"id": 1, "location": {"lat": -6.1745, "lon": 106.8446}, "delivery": [1], "service": 300},
            {"id": 2, "location": {"lat": -6.1754, "lon": 106.8272}, "delivery": [1], "service": 300},
        ],
        "geometry": True,
        "depart_at": "2027-01-12T08:00",
        "vmm": {"tolls": True},
    }


def test_request_without_choices():
    body = build_request(DEPOT, STOPS, [Vehicle()], return_to_depot=False)
    assert set(body) == {"vehicles", "jobs", "geometry"}
    assert "end" not in body["vehicles"][0] and "plate" not in body["vehicles"][0]


def test_plan():
    plan = read_plan(ANSWER, DEPART, 4)
    assert [route.vehicle for route in plan.routes] == [0, 2]
    first = plan.routes[0]
    assert [(visit.stop, visit.order) for visit in first.visits] == [(1, 1), (0, 2), (3, 3)]
    assert first.visits[0].arrival == datetime(2027, 1, 12, 8, 32, 47)
    assert first.end == datetime(2027, 1, 12, 9, 52, 11)
    assert len(first.lines) == 1 and len(first.lines[0]) == 2
    assert plan.idle == [1, 3]
    assert plan.unassigned == [(2, False), (4, True)]
    assert (plan.distance_m, plan.driving_s) == (35899, 6431)
    assert plan.tolls["total"] == 22000


def test_route_without_a_road_line():
    route = read_plan(ANSWER, DEPART, 4).routes[1]
    assert route.lines == [] and route.tolls is None
    assert route.end == datetime(2027, 1, 12, 8, 10)


def test_empty_answer():
    plan = read_plan({"routes": [], "unassigned": [{"id": 1}]}, DEPART, 1)
    assert plan.routes == [] and plan.idle == [0] and plan.unassigned == [(0, False)]
