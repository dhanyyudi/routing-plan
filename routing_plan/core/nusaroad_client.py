"""NusaRoad API client.

NusaRoad (https://route.dhanypedia.com) serves a subset of the Valhalla
API for Indonesia. Requests and responses keep the Valhalla shape, so this
client only changes what differs:

- requests carry an API key, which QGIS adds from its encrypted
  authentication database (see ``core/auth.py``). Without a key they go to a
  demo server with small limits, which adds a key of its own. The plugin
  itself has no key, because everybody can read its code;
- vehicles are profiles sent in ``vmm.profile`` instead of ``costing``;
- only the paths in ``SUPPORTED_PATHS`` exist.
"""

from .engine import NUSAROAD_PROFILE_COSTING
from .valhalla_client import VALID_COSTING_MODES, ValhallaClient, ValhallaError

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

    def __init__(self, endpoint=NUSAROAD_ENDPOINT, timeout=60, authcfg=""):
        super().__init__(
            endpoint=endpoint if authcfg else NUSAROAD_DEMO_ENDPOINT, timeout=timeout,
        )
        self.authcfg = authcfg

    def _do_request(self, path, payload):
        if path not in SUPPORTED_PATHS:
            raise ValhallaError("unsupported", path, f"NusaRoad has no {path} endpoint")
        return super()._do_request(path, self._to_nusaroad(payload))

    @staticmethod
    def _to_nusaroad(payload):
        """Translate a Valhalla payload into a NusaRoad one."""
        body = dict(payload)

        mode = COSTING_PROFILE.get(body["costing"], body["costing"])
        base = NUSAROAD_PROFILE_COSTING[mode]
        options = (body.get("costing_options") or {}).get(base, {})
        if VEHICLE_SIZE_KEYS & set(options):
            # A custom size only takes effect without a profile.
            body["costing"] = base
        else:
            del body["costing"]
            body["vmm"] = {"profile": mode}

        # The API has no Indonesian instructions yet; the plugin translates
        # the English ones itself.
        if "directions_options" in body:
            body["directions_options"] = {**body["directions_options"], "language": "en-US"}

        # Type 3 (time-independent) is not in the API. Without a date_time the
        # route is time-independent too.
        if (body.get("date_time") or {}).get("type") == 3:
            del body["date_time"]
        return body
