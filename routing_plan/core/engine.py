"""Routing engine protocol, constants, and helpers.

Defines the informal engine interface and shared costing lists.
Both ValhallaClient and OSRMClient implement the applicable methods
from this protocol and return Valhalla-shaped responses so downstream
consumers (renderer, exporter, dock) work unchanged.
"""

from __future__ import annotations

VALHALLA_COSTINGS: list[tuple[str, str]] = [
    ("auto", "Auto"),
    ("truck", "Truck"),
    ("bus", "Bus"),
    ("taxi", "Taxi"),
    ("motor_scooter", "Motor Scooter"),
    ("motorcycle", "Motorcycle"),
    ("bicycle", "Bicycle"),
    ("pedestrian", "Pedestrian"),
]

OSRM_PROFILES: list[tuple[str, str]] = [
    ("car", "Car"),
    ("bike", "Bike"),
    ("foot", "Foot"),
]

# OSRM profile to Valhalla costing name (for display / matching)
OSRM_TO_VALHALLA_COSTING: dict[str, str] = {
    "car": "auto",
    "bike": "bicycle",
    "foot": "pedestrian",
}

# Valhalla costing → OSRM profile
VALHALLA_TO_OSRM_COSTING: dict[str, str] = {
    "auto": "car",
    "truck": "car",
    "bus": "car",
    "taxi": "car",
    "motor_scooter": "car",
    "motorcycle": "car",
    "bicycle": "bike",
    "pedestrian": "foot",
}


NUSAROAD_PROFILES: list[tuple[str, str]] = [
    ("car", "Car"),
    ("motorcycle", "Motorcycle"),
    ("motor-scooter", "Motor Scooter"),
    ("taxi", "Taxi"),
    ("van", "Van"),
    ("light-truck-4t", "Light Truck 4T"),
    ("truck", "Truck"),
    ("bus", "Bus"),
    ("bicycle", "Bicycle"),
    ("pedestrian", "Pedestrian"),
]

# NusaRoad profile → the Valhalla costing it is built on. Settings in
# ``costing_options`` go under the costing name.
NUSAROAD_PROFILE_COSTING: dict[str, str] = {
    "car": "auto",
    "motorcycle": "motorcycle",
    "motor-scooter": "motor_scooter",
    "taxi": "taxi",
    "van": "truck",
    "light-truck-4t": "truck",
    "truck": "truck",
    "bus": "bus",
    "bicycle": "bicycle",
    "pedestrian": "pedestrian",
}

# Engines that offer each feature, in the order the dialogs show them.
FEATURE_ENGINES: dict[str, tuple[str, ...]] = {
    "route": ("nusaroad", "valhalla", "osrm"),
    "isochrone": ("nusaroad", "valhalla"),
    "matrix": ("nusaroad", "valhalla", "osrm"),
    "fleet": ("nusaroad",),
    "geocode": ("nusaroad",),
    "geocode_table": ("nusaroad",),
    "nearby": ("nusaroad",),
    "match": ("nusaroad", "valhalla", "osrm"),
    "locate": ("valhalla", "osrm"),
    "elevation": ("valhalla",),
    "expansion": ("valhalla",),
}


def costings_for(engine: str) -> list[tuple[str, str]]:
    """Return the list of (value, label) costing/profiles for the given engine."""
    if engine == "osrm":
        return list(OSRM_PROFILES)
    if engine == "nusaroad":
        return list(NUSAROAD_PROFILES)
    return list(VALHALLA_COSTINGS)


def base_costing(engine: str, mode: str) -> str:
    """Return the Valhalla costing behind a mode of ``engine``."""
    if engine == "osrm":
        return OSRM_TO_VALHALLA_COSTING.get(mode, mode)
    if engine == "nusaroad":
        return NUSAROAD_PROFILE_COSTING.get(mode, mode)
    return mode


class EngineCapabilityError(NotImplementedError):
    """Raised when an engine does not support a requested feature."""

    def __init__(self, feature: str) -> None:
        super().__init__(f"{feature} not supported by this engine")
