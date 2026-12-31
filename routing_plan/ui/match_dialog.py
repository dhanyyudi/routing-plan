"""Map Matching window: put a GPS trace on the road network."""

from qgis.PyQt.QtWidgets import QCheckBox

from ..core.core import client_for
from ..i18n import tr
from .points import TraceSource
from .widgets import Dropdown, RoutingDialog, group, scroll_page, section


class MatchDialog(RoutingDialog):
    feature = "match"
    title_key = "match_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 520)
        self.resize(520, 600)
        self.add_compute(tr("match_compute"), self._on_compute)

    def build_body(self):
        self.trace = TraceSource(self.core, ("layer", "file", "polyline"))
        self.shape_match = Dropdown(tr("match_shape_match"), [
            (value, tr(f"match_{value}")) for value in ("walk_or_snap", "map_snap", "edge_walk")
        ])
        self._shape_group = group(
            tr("match_shape_match"), self.shape_match, tip=tr("match_shape_hint"),
        )
        self.attributes_check = QCheckBox(tr("match_with_attributes"))
        return scroll_page(
            section(tr("match_source_label"), self.trace),
            section(tr("vehicle_label"), self.mode_group),
            self._shape_group,
            self.attributes_check,
        )

    def on_engine_changed(self):
        super().on_engine_changed()
        engine = self.engine()
        self._shape_group.setVisible(engine != "osrm")
        self.attributes_check.setVisible(engine == "valhalla")

    def _on_compute(self):
        try:
            points = self.trace.points()
        except ValueError as e:
            self.show_problem(str(e))
            return
        engine, mode = self.engine(), self.mode_group.value()
        shape_match = self.shape_match.value()
        with_attributes = engine == "valhalla" and self.attributes_check.isChecked()
        client = client_for(engine)

        def work():
            if engine == "osrm":
                shape = ";".join(f"{p['lon']},{p['lat']}" for p in points)
                return client.trace_route(shape, mode), None
            route = client.trace_route(points, mode, shape_match=shape_match)
            attributes = None
            if with_attributes:
                attributes = client.trace_attributes(points, mode, shape_match=shape_match)
            return route, attributes

        self.run_task(tr("match_loading"), work, self._on_done)

    def _on_done(self, result):
        from ..core.match_renderer import build_attributes_table, build_matched_route_layer
        from ..core.route_renderer import build_maneuvers_layer

        route, attributes = result
        build_matched_route_layer(route)
        build_maneuvers_layer(route)
        if attributes:
            build_attributes_table(attributes)
        confidence = route.get("confidence")
        if confidence is None:
            self.show_success(tr("match_done"))
        else:
            self.show_success(tr("match_confidence", conf=round(confidence * 100)))
