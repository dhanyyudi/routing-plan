import json

from .settings import DEFAULT_ENDPOINT_VALHALLA

USER_AGENT = b"RoutingPlanQGIS/1.1.1"
# The public Valhalla server asks published apps to send this header.
CLIENT_ID = b"routing-plan-qgis"


# ── polyline6 decoder ──────────────────────────────────────────────

def decode_polyline6(encoded):
    coords, index, lat, lon = [], 0, 0, 0
    while index < len(encoded):
        for coord_idx in range(2):
            shift, result = 0, 0
            while True:
                b = ord(encoded[index]) - 63
                index += 1
                result |= (b & 0x1F) << shift
                shift += 5
                if b < 0x20:
                    break
            delta = ~(result >> 1) if (result & 1) else (result >> 1)
            if coord_idx == 0:
                lat += delta
            else:
                lon += delta
        coords.append((lat / 1e6, lon / 1e6))
    return coords


def shape_points(shape):
    """Return ``shape`` as the list of points that ``/trace_route`` expects.

    Accepts that list, a ``"lon,lat;lon,lat"`` string, or an encoded
    polyline6. An encoded polyline never contains a comma.
    """
    if not isinstance(shape, str):
        return shape
    if "," in shape:
        pairs = (pair.split(",") for pair in shape.split(";") if pair)
        return [{"lat": float(lat), "lon": float(lon)} for lon, lat in pairs]
    return [{"lat": lat, "lon": lon} for lat, lon in decode_polyline6(shape)]


def flat_matrix(response):
    """Return a matrix response with one flat list of pairs.

    Valhalla nests ``sources_to_targets`` as one row per source. The
    renderer and the exporter read a flat list, as OSRM responses have.
    """
    pairs = []
    for row in response.get("sources_to_targets", []):
        pairs.extend(row if isinstance(row, list) else [row])
    return {**response, "sources_to_targets": pairs}


def locate_results(response, count):
    """Convert a verbose ``/locate`` response for one point into
    ``{"results": [...]}`` with the nearest ``count`` roads."""
    edges = (response[0].get("edges") if response else None) or []
    results, seen = [], set()
    for edge in sorted(edges, key=lambda e: e.get("distance", 0)):
        info = edge.get("edge_info", {})
        way_id = info.get("way_id")
        # A two-way road has one edge for each direction.
        if way_id in seen:
            continue
        seen.add(way_id)
        results.append({
            "lat": edge["correlated_lat"],
            "lon": edge["correlated_lon"],
            "name": ", ".join(info.get("names", [])),
            "distance_m": edge.get("distance", 0),
            "way_ids": [way_id],
            "road_class": edge.get("edge", {}).get("classification", {}).get("classification", ""),
        })
    return {"results": results[:count]}


# ── error classification ───────────────────────────────────────────

NO_ROUTE_CODES = {442, 444}
OUT_OF_COVERAGE_CODES = {171, 170, 154}

# NusaRoad error codes (https://route.dhanypedia.com/docs) by error kind.
NUSAROAD_ERROR_KINDS = {
    "invalid_key": "auth",
    "origin_not_allowed": "auth_browser_key",
    "action_not_allowed": "plan",
    "feature_not_allowed": "plan",
    "profile_not_allowed": "plan",
    "matrix_too_large": "too_large",
    "isochrone_too_large": "too_large",
    "too_many_locations": "too_large",
    "body_too_large": "too_large",
    "fleet_too_large": "fleet_too_large",
    "solver_error": "unavailable",
    "fleet_unavailable": "unavailable",
    "geocoder_unavailable": "unavailable",
    "rate_limited": "rate_limited",
    "quota_exceeded": "quota",
    "upstream_unavailable": "unavailable",
    "not_ready": "unavailable",
    "upstream_timeout": "unavailable",
    "upstream_unreachable": "unavailable",
    "outside_service_area": "out_of_coverage",
    # Only from the demo server, for requests without a key.
    "demo_limit": "demo_limit",
    "demo_quota": "demo_quota",
    "demo_feature": "demo_feature",
    "demo_unavailable": "demo_unavailable",
}


class ValhallaError(Exception):
    def __init__(self, kind, code, message, raw=None, retry_after=None):
        self.kind = kind
        self.code = code
        self.message = message
        self.raw = raw
        self.retry_after = retry_after
        super().__init__(message)

    def __str__(self):
        return f"[{self.kind}] {self.message} (code={self.code})"


def _classify_error(status, body, retry_after=None):
    try:
        data = json.loads(body) if isinstance(body, (str, bytes)) else body
        code = data.get("error_code")
        msg = data.get("error", "Unknown error")
    except Exception:
        kind = {429: "rate_limited", 502: "unavailable", 503: "unavailable",
                504: "unavailable"}.get(status, "invalid")
        return ValhallaError(kind, status, str(body)[:500], retry_after=retry_after)
    if isinstance(msg, dict):
        # NusaRoad sends an object; Valhalla itself sends text.
        code = msg.get("code")
        kind = NUSAROAD_ERROR_KINDS.get(code, "invalid")
        return ValhallaError(kind, code, msg.get("message", ""), data, retry_after)
    if status == 429:
        return ValhallaError("rate_limited", status, msg, data, retry_after)
    if code in NO_ROUTE_CODES:
        return ValhallaError("no_route", code, msg, data)
    if code in OUT_OF_COVERAGE_CODES:
        return ValhallaError("out_of_coverage", code, msg, data)
    return ValhallaError("invalid", code, msg, data)


# ── ValhallaClient ─────────────────────────────────────────────────

VALID_COSTING_MODES = frozenset({
    "auto", "truck", "bus", "taxi",
    "motor_scooter", "motorcycle", "bicycle", "pedestrian",
})


class ValhallaClient:
    """Client for a Valhalla server: the public one or the user's own."""

    costing_modes = VALID_COSTING_MODES
    # Id of a QGIS authentication configuration to add to every request.
    authcfg = ""

    def __init__(self, endpoint=DEFAULT_ENDPOINT_VALHALLA, timeout=60):
        self.endpoint = endpoint.rstrip("/")
        self.timeout = timeout

    def _check_costing(self, costing):
        if costing not in self.costing_modes:
            raise ValueError(
                f"Invalid costing mode '{costing}'. "
                f"Valid: {', '.join(sorted(self.costing_modes))}"
            )

    def route(self, waypoints, costing="auto", costing_options=None,
              directions_options=None, alternates=0, date_time=None,
              exclude_polygons=None):
        payload = self._build_payload(
            waypoints, costing, costing_options, directions_options,
            alternates, date_time, exclude_polygons,
        )
        return self._do_request("/route", payload)

    def optimized_route(self, waypoints, costing="auto", costing_options=None,
                        directions_options=None, alternates=0, date_time=None,
                        exclude_polygons=None):
        payload = self._build_payload(
            waypoints, costing, costing_options, directions_options,
            alternates, date_time, exclude_polygons,
        )
        return self._do_request("/optimized_route", payload)

    def isochrone(self, location, costing="auto", contours=None,
                  polygons=True, denoise=None, generalize=None,
                  show_locations=False, date_time=None,
                  costing_options=None):
        """Call Valhalla ``/isochrone`` and return the GeoJSON response.

        ``location`` is a dict with ``{"lat": ..., "lon": ...}``.
        ``contours`` is a list of ``{"time": N, "color": "RRGGBB"}``
        or ``{"distance": N, "color": "RRGGBB"}``.
        """
        self._check_costing(costing)
        payload = {
            "locations": [{"lat": location["lat"], "lon": location["lon"]}],
            "costing": costing,
            "contours": contours or [{"time": 15}],
            "polygons": polygons,
            "id": "routing-plan-isochrone",
        }
        if denoise is not None:
            payload["denoise"] = denoise
        if generalize is not None and generalize > 0:
            payload["generalize"] = generalize
        if show_locations:
            payload["show_locations"] = True
        if date_time:
            payload["date_time"] = date_time
        if costing_options:
            payload["costing_options"] = costing_options
        return self._do_request("/isochrone", payload)

    def matrix(self, sources, targets, costing="auto", date_time=None,
               costing_options=None):
        """Call Valhalla ``/sources_to_targets``."""
        self._check_costing(costing)
        src_locs = [{"lat": s.lat, "lon": s.lon} for s in sources]
        tgt_locs = [{"lat": t.lat, "lon": t.lon} for t in targets]
        payload = {
            "sources": src_locs,
            "targets": tgt_locs,
            "costing": costing,
            "id": "routing-plan-matrix",
        }
        if date_time:
            payload["date_time"] = date_time
        if costing_options:
            payload["costing_options"] = costing_options
        return flat_matrix(self._do_request("/sources_to_targets", payload))

    def trace_route(self, shape, costing="auto", shape_match="walk_or_snap",
                    costing_options=None, filters=None):
        """Call Valhalla ``/trace_route``."""
        self._check_costing(costing)
        payload = {
            "shape": shape_points(shape),
            "costing": costing,
            "shape_match": shape_match,
            "directions_options": {"units": "kilometers"},
            "id": "routing-plan-match",
        }
        if costing_options:
            payload["costing_options"] = costing_options
        if filters:
            payload["filters"] = filters
        return self._do_request("/trace_route", payload)

    def trace_attributes(self, shape, costing="auto", shape_match="walk_or_snap",
                         filters=None, costing_options=None):
        """Call Valhalla ``/trace_attributes``."""
        self._check_costing(costing)
        payload = {
            "shape": shape_points(shape),
            "costing": costing,
            "shape_match": shape_match,
            "id": "routing-plan-match-attr",
        }
        if filters:
            payload["filters"] = filters
        else:
            payload["filters"] = {
                "attributes": [
                    "edge.names", "edge.road_class", "edge.speed", "edge.length",
                ],
                "action": "include",
            }
        if costing_options:
            payload["costing_options"] = costing_options
        return self._do_request("/trace_attributes", payload)

    def expansion(self, action="route", locations=None, sources=None, targets=None,
                  costing="auto", contours=None, skip_opposites=True, dedupe=True,
                  expansion_properties=None, costing_options=None):
        """Call Valhalla ``/expansion``."""
        self._check_costing(costing)
        payload = {
            "action": action,
            "costing": costing,
            "skip_opposites": skip_opposites,
            "dedupe": dedupe,
            "id": "routing-plan-expansion",
        }
        if expansion_properties:
            payload["expansion_properties"] = expansion_properties
        else:
            payload["expansion_properties"] = ["duration", "distance", "cost", "edge_status"]
        if locations:
            payload["locations"] = [{"lat": w.lat, "lon": w.lon} for w in locations]
        if sources:
            payload["sources"] = [{"lat": s.lat, "lon": s.lon} for s in sources]
        if targets:
            payload["targets"] = [{"lat": t.lat, "lon": t.lon} for t in targets]
        if contours:
            payload["contours"] = contours
        if costing_options:
            payload["costing_options"] = costing_options
        return self._do_request("/expansion", payload)

    def height(self, shape=None, encoded_polyline=None, shape_format="polyline6",
               range=True, height_precision=1, resample_distance=None):
        """Call Valhalla ``/height``."""
        payload = {
            "range": range,
            "height_precision": height_precision,
            "id": "routing-plan-elevation",
        }
        if encoded_polyline:
            payload["encoded_polyline"] = encoded_polyline
            payload["shape_format"] = shape_format
        elif shape:
            payload["shape"] = shape
            payload["shape_format"] = shape_format
        if resample_distance:
            payload["resample_distance"] = resample_distance
        return self._do_request("/height", payload)

    def locate(self, locations, costing="auto", verbose=True):
        """Call Valhalla ``/locate``.

        ``locations`` is a list of ``{"lat": ..., "lon": ...}`` dicts. The
        response is a list with one entry per location; ``locate_results()``
        turns it into the shape that the renderer reads.
        """
        self._check_costing(costing)
        payload = {
            "locations": [{"lat": loc["lat"], "lon": loc["lon"]} for loc in locations],
            "costing": costing,
            "verbose": verbose,
            "id": "routing-plan-locate",
        }
        return self._do_request("/locate", payload)

    def _build_payload(self, waypoints, costing, costing_options,
                       directions_options, alternates, date_time,
                       exclude_polygons):
        self._check_costing(costing)
        locs = []
        for wp in waypoints:
            loc = {"lat": wp.lat, "lon": wp.lon, "type": "break"}
            if wp.name:
                loc["name"] = wp.name
            locs.append(loc)
        payload = {
            "locations": locs,
            "costing": costing,
            "directions_options": directions_options or {
                "units": "kilometers",
                "language": "en",
                "directions_type": "instructions",
            },
            "id": "routing-plan-qgis",
        }
        if costing_options:
            payload["costing_options"] = costing_options
        if alternates:
            payload["alternates"] = alternates
        if date_time:
            payload["date_time"] = date_time
        if exclude_polygons:
            payload["exclude_polygons"] = exclude_polygons
        return payload

    def _do_request(self, path, payload):
        from qgis.PyQt.QtCore import QUrl, QByteArray
        from qgis.PyQt.QtNetwork import QNetworkRequest
        from qgis.core import QgsBlockingNetworkRequest

        url = QUrl(self.endpoint + path)
        request = QNetworkRequest(url)
        request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
        request.setRawHeader(b"User-Agent", USER_AGENT)
        request.setRawHeader(b"X-Client-Id", CLIENT_ID)
        request.setTransferTimeout(self.timeout * 1000)
        body = QByteArray(json.dumps(payload).encode("utf-8"))

        blocking = QgsBlockingNetworkRequest()
        if self.authcfg:
            blocking.setAuthCfg(self.authcfg)
        err_code = blocking.post(request, body)

        # QGIS also reports an error code for HTTP 4xx and 5xx. Those replies
        # have a status and a body that explains the problem, so only a
        # request without a status is a network error.
        reply = blocking.reply()
        status = http_status(reply)
        if not status:
            # QGIS gives no message when the timeout stops the request.
            message = blocking.errorMessage() or f"no answer in {self.timeout} s"
            raise ValhallaError("network", err_code, message)

        raw_body = bytes(reply.content()).decode("utf-8", errors="replace")
        if 200 <= status < 300:
            return self._read_headers(json.loads(raw_body), reply)

        retry_after = header_text(reply, b"Retry-After")
        raise _classify_error(
            status, raw_body, int(retry_after) if retry_after.isdigit() else None,
        )

    def _read_headers(self, data, _reply):
        """Return ``data`` with what a server tells in response headers.
        Valhalla itself tells nothing there."""
        return data


def header_text(reply, name):
    """A response header as text, or an empty string when it is absent."""
    return bytes(reply.rawHeader(name)).decode("ascii", errors="ignore")


def http_status(reply):
    """HTTP status of a QGIS network reply, or 0 when no reply arrived."""
    from qgis.PyQt.QtNetwork import QNetworkRequest

    value = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
    return value if isinstance(value, int) else 0
