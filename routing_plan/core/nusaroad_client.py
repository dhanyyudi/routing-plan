"""NusaRoad API client.

NusaRoad (https://route.dhanypedia.com) serves a subset of the Valhalla
API for Indonesia. Requests and responses keep the Valhalla shape, so this
client only changes what differs:

- requests carry an API key, which QGIS adds from its encrypted
  authentication database (see ``core/auth.py``). Without a key they go to a
  demo server with small limits, which adds a key of its own. The plugin
  itself has no key, because everybody can read its code;
- vehicles are profiles sent in ``vmm.profile`` instead of ``costing``;
- ``vmm`` can also have the plate and toll price choices of
  ``core/road_costs.py``;
- only the paths in ``SUPPORTED_PATHS`` exist, plus ``/fleet`` and the
  address and place search, which Valhalla does not have.
"""

from .engine import NUSAROAD_PROFILE_COSTING
from .valhalla_client import (
    VALID_COSTING_MODES, ValhallaClient, ValhallaError, header_text,
)

NUSAROAD_ENDPOINT = "https://routing-api.dhanypedia.com/v1"
NUSAROAD_DEMO_ENDPOINT = "https://route.dhanypedia.com/api/plugin"

SUPPORTED_PATHS = frozenset({
    "/route", "/optimized_route", "/isochrone",
    "/sources_to_targets", "/trace_route",
})

# A profile fixes these values and the API ignores replacements for them.
VEHICLE_SIZE_KEYS = frozenset({"height", "width", "length", "weight"})

# Plain costings that have a profile under another name.
COSTING_PROFILE = {"auto": "car", "motor_scooter": "motor-scooter"}


class NusaRoadClient(ValhallaClient):
    costing_modes = VALID_COSTING_MODES | frozenset(NUSAROAD_PROFILE_COSTING)

    def __init__(self, endpoint=NUSAROAD_ENDPOINT, timeout=60, authcfg="", vmm=None):
        """``vmm`` has the choices ``plate``, ``tolls`` and ``toll_class``.
        They go with every request of this client."""
        super().__init__(
            endpoint=endpoint if authcfg else NUSAROAD_DEMO_ENDPOINT, timeout=timeout,
        )
        self.authcfg = authcfg
        self.vmm = dict(vmm or {})

    def fleet(self, body):
        """Call ``/fleet`` with a body from ``core/fleet.py``."""
        if not self.authcfg:
            raise ValhallaError("needs_key", "/fleet", "the demo has no fleet planning")
        return super()._do_request("/fleet", body)

    # ── addresses and places ────────────────────────────────────
    # The API refuses unknown fields here, so these requests have no vehicle.

    def geocode(self, text, near=None, limit=5):
        """Find ``text``. Results close to ``near``, a (lat, lon) pair, come first."""
        body = {"text": text, "limit": limit}
        if near:
            body["near"] = {"lat": near[0], "lon": near[1]}
        return super()._do_request("/geocode", body)

    def geocode_batch(self, texts):
        """Find at most 100 addresses. Returns one row for each, in the same order."""
        if not self.authcfg:
            raise ValhallaError("needs_key", "/geocode_batch", "the demo has no address tables")
        rows = [{"id": number, "text": text} for number, text in enumerate(texts)]
        return super()._do_request("/geocode_batch", {"rows": rows, "limit": 1})["rows"]

    def reverse_geocode(self, lat, lon):
        return super()._do_request("/reverse_geocode", {"lat": lat, "lon": lon, "limit": 1})

    def nearby(self, lat, lon, category=None, text=None, radius_m=1000, limit=20):
        """Find places around a point, by ``category`` or by ``text``."""
        what = {"category": category} if category else {"text": text}
        return super()._do_request(
            "/nearby", {"lat": lat, "lon": lon, **what, "radius_m": radius_m, "limit": limit},
        )

    def _do_request(self, path, payload):
        if path not in SUPPORTED_PATHS:
            raise ValhallaError("unsupported", path, f"NusaRoad has no {path} endpoint")
        return super()._do_request(path, self._to_nusaroad(payload))

    def _read_headers(self, data, reply):
        """Add ``road_rules``: what the server did with the plate."""
        rules = header_text(reply, b"X-VMM-Road-Rules")
        if "plate" in self.vmm and rules:
            metres = header_text(reply, b"X-VMM-Road-Rules-Metres")
            data["road_rules"] = {
                "active": "odd-even" in rules,
                "metres": int(metres) if metres.isdigit() else 0,
            }
        return data

    def _to_nusaroad(self, payload):
        """Translate a Valhalla payload into a NusaRoad one."""
        body = dict(payload)
        vmm = dict(self.vmm)

        mode = COSTING_PROFILE.get(body["costing"], body["costing"])
        base = NUSAROAD_PROFILE_COSTING[mode]
        options = (body.get("costing_options") or {}).get(base, {})
        if VEHICLE_SIZE_KEYS & set(options):
            # A custom size only takes effect without a profile.
            body["costing"] = base
        else:
            del body["costing"]
            vmm["profile"] = mode
        if vmm:
            body["vmm"] = vmm

        if "directions_options" in body:
            options = body["directions_options"]
            language = "id-ID" if options.get("language") == "id" else "en-US"
            body["directions_options"] = {**options, "language": language}

        # Type 3 (time-independent) is not in the API. Without a date_time the
        # route is time-independent too.
        if (body.get("date_time") or {}).get("type") == 3:
            del body["date_time"]
        return body
