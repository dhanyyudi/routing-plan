"""Fleet planning of NusaRoad: the request, and a plan from the answer.

The API divides the stops over the vehicles and finds the order of each
vehicle. This module has no QGIS imports.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional

from .valhalla_client import decode_polyline6

TIME_FORMAT = "%Y-%m-%d %H:%M"


@dataclass
class Vehicle:
    profile: str = "car"
    capacity: int = 10  # the most stops that it can take
    plate: Optional[str] = None


@dataclass
class Visit:
    stop: int  # index in the list of stops
    order: int  # from 1
    arrival: datetime


@dataclass
class VehicleRoute:
    vehicle: int  # index in the list of vehicles
    distance_m: float
    driving_s: float
    end: datetime
    visits: list = field(default_factory=list)
    lines: list = field(default_factory=list)  # [[(lat, lon), ...], ...]
    tolls: Optional[dict] = None


@dataclass
class FleetPlan:
    routes: list
    unassigned: list  # [(index of the stop, True when no road goes there)]
    idle: list  # indexes of the vehicles that stay at the depot
    tolls: Optional[dict] = None  # total and complete, of all vehicles

    @property
    def distance_m(self):
        return sum(route.distance_m for route in self.routes)

    @property
    def driving_s(self):
        return sum(route.driving_s for route in self.routes)


def build_request(depot, stops, vehicles, service_s=0, depart_at=None,
                  return_to_depot=True, tolls=False):
    """The body for ``/fleet``. Job ``n`` is stop ``n - 1``, and vehicle ``n``
    is vehicle ``n - 1``, because the ids start at 1."""
    start = {"lat": depot.lat, "lon": depot.lon}
    body = {"vehicles": [], "jobs": [], "geometry": True}
    for number, vehicle in enumerate(vehicles, 1):
        item = {
            "id": number, "profile": vehicle.profile,
            "capacity": [vehicle.capacity], "start": start,
        }
        if return_to_depot:
            item["end"] = start
        if vehicle.plate:
            item["plate"] = vehicle.plate
        body["vehicles"].append(item)
    for number, stop in enumerate(stops, 1):
        body["jobs"].append({
            "id": number, "location": {"lat": stop.lat, "lon": stop.lon},
            "delivery": [1], "service": service_s,
        })
    if depart_at:
        body["depart_at"] = depart_at
    if tolls:
        body["vmm"] = {"tolls": True}
    return body


def read_plan(response, depart, vehicle_count):
    """Read the answer of ``/fleet``. Its times are seconds after ``depart``."""
    routes = []
    for item in response.get("routes") or []:
        steps = item.get("steps") or []
        jobs = [step for step in steps if step.get("type") == "job"]
        routes.append(VehicleRoute(
            vehicle=item["vehicle"] - 1,
            distance_m=item.get("distance", 0),
            driving_s=item.get("duration", 0),
            end=depart + timedelta(seconds=steps[-1].get("arrival", 0) if steps else 0),
            visits=[
                Visit(step["id"] - 1, order, depart + timedelta(seconds=step.get("arrival", 0)))
                for order, step in enumerate(jobs, 1)
            ],
            lines=[decode_polyline6(leg.get("shape", "")) for leg in item.get("legs") or []],
            tolls=item.get("tolls"),
        ))
    routes.sort(key=lambda route: route.vehicle)
    used = {route.vehicle for route in routes}
    return FleetPlan(
        routes=routes,
        unassigned=[
            (item["id"] - 1, item.get("reason") == "unreachable_location")
            for item in response.get("unassigned") or []
        ],
        idle=[index for index in range(vehicle_count) if index not in used],
        tolls=(response.get("summary") or {}).get("tolls"),
    )
