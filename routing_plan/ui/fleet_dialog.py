"""Fleet window: divide the stops over several vehicles."""

from datetime import datetime

from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QHBoxLayout, QSpinBox, QVBoxLayout, QWidget,
)

from ..core.core import client_for
from ..core.fleet import Vehicle, build_request, read_plan
from ..core.maneuver_formatter import format_distance, format_duration
from ..core.road_costs import offers_plate, toll_total
from ..i18n import language, tr
from .points import PointField, PointTable, point_list
from .road_rules import TimeField, plate_items
from .widgets import (
    RoutingDialog, button, form_rows, label, mode_items, scroll_page, section,
)


class VehicleRow(QWidget):
    """Type, capacity and plate of one vehicle."""

    def __init__(self, on_remove, vehicle):
        super().__init__()
        self.number = label("", "hint", wrap=False)
        self.number.setMinimumWidth(20)
        self.profile = QComboBox()
        for value, text in mode_items("nusaroad"):
            self.profile.addItem(text, value)
        self.profile.setCurrentIndex(max(0, self.profile.findData(vehicle.profile)))
        self.capacity = QSpinBox()
        self.capacity.setRange(1, 1000)
        self.capacity.setPrefix(tr("fleet_capacity_prefix"))
        self.capacity.setValue(vehicle.capacity)
        self.plate = QComboBox()
        for value, text in plate_items():
            self.plate.addItem(tr("fleet_plate", plate=text), value)
        self.plate.setCurrentIndex(max(0, self.plate.findData(vehicle.plate or "")))
        self.remove_btn = button(tr("remove"), "quiet")
        self.remove_btn.clicked.connect(lambda: on_remove(self))

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(self.number)
        layout.addWidget(self.profile, 1)
        # No stretch: the number field gets the width that its text needs in the font of the system.
        layout.addWidget(self.capacity)
        layout.addWidget(self.plate, 1)
        layout.addWidget(self.remove_btn)
        self.profile.currentIndexChanged.connect(lambda _: self._refresh())
        self._refresh()

    def _refresh(self):
        self.plate.setEnabled(offers_plate("nusaroad", self.profile.currentData()))

    def vehicle(self):
        plate = self.plate.currentData() if self.plate.isEnabled() else None
        return Vehicle(self.profile.currentData(), self.capacity.value(), plate or None)


class VehicleList(QWidget):
    def __init__(self):
        super().__init__()
        self._rows = []
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(8)
        for _ in range(2):
            self.add()

    def add(self):
        """Add a vehicle like the last one."""
        like = self._rows[-1].vehicle() if self._rows else Vehicle()
        row = VehicleRow(self._remove, like)
        self._rows.append(row)
        self._layout.addWidget(row)
        self._renumber()

    def _remove(self, row):
        self._rows.remove(row)
        self._layout.removeWidget(row)
        row.hide()
        row.deleteLater()
        self._renumber()

    def _renumber(self):
        for number, row in enumerate(self._rows, 1):
            row.number.setText(str(number))
            row.remove_btn.setEnabled(len(self._rows) > 1)

    def vehicles(self):
        return [row.vehicle() for row in self._rows]


class FleetDialog(RoutingDialog):
    feature = "fleet"
    title_key = "fleet_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        # Each field of a vehicle shows its longest text. A narrower window would hide the last button.
        self.setMinimumSize(680, 600)
        self.resize(700, 760)
        self.add_compute(tr("fleet_compute"), self._on_compute)

    def build_body(self):
        self.depot = PointField(self)
        self.return_check = QCheckBox(tr("fleet_return"))
        self.return_check.setChecked(True)
        self.stops = PointTable()
        self.vehicles = VehicleList()
        add_btn = button(tr("fleet_add_vehicle"))
        add_btn.clicked.connect(self.vehicles.add)
        add_row = QHBoxLayout()
        add_row.addWidget(add_btn)
        add_row.addStretch()
        self.service = QSpinBox()
        self.service.setRange(0, 600)
        self.service.setValue(5)
        self.service.setSuffix(tr("minutes_suffix"))
        self.time = TimeField()
        self.tolls = QCheckBox(tr("tolls_add"))
        return scroll_page(
            section(tr("fleet_depot"), self.depot, self.return_check),
            point_list(self, tr("fleet_stops"), self.stops),
            section(
                tr("fleet_vehicles"), self.vehicles, add_row, label(tr("fleet_vehicles_hint"), "hint"),
            ),
            section(tr("time_label"), self.time),
            section(
                tr("tab_options"), form_rows((tr("fleet_service"), self.service)), self.tolls,
            ),
        )

    def _on_compute(self):
        depot, stops = self.depot.waypoint(), list(self.stops.points)
        if not stops:
            self.show_problem(tr("fleet_no_stops"))
            return
        invalid = self.stops.invalid_rows()
        if invalid:
            rows = ", ".join(str(row + 1) for row in invalid)
            self.show_problem(tr("invalid_points", rows=rows))
            return
        vehicles, depart_at = self.vehicles.vehicles(), self.time.text()
        depart = datetime.fromisoformat(depart_at) if depart_at else datetime.now()
        body = build_request(
            depot, stops, vehicles, service_s=self.service.value() * 60, depart_at=depart_at,
            return_to_depot=self.return_check.isChecked(), tolls=self.tolls.isChecked(),
        )
        client = client_for("nusaroad")
        self.run_task(
            tr("fleet_loading"),
            lambda: client.fleet(body),
            lambda response: self._on_done(
                read_plan(response, depart, len(vehicles)), depot, stops, vehicles,
            ),
        )

    def _on_done(self, plan, depot, stops, vehicles):
        from ..core.fleet_renderer import (
            ROUTES_LAYER_NAME, STOPS_LAYER_NAME, build_fleet_routes, build_fleet_stops,
        )
        from ..core.route_renderer import remove_layers, zoom_to_result
        from ..core.settings import PluginSettings

        if PluginSettings.get_auto_clear_previous():
            remove_layers(ROUTES_LAYER_NAME, STOPS_LAYER_NAME)
        routes_layer = build_fleet_routes(plan, vehicles)
        stops_layer = build_fleet_stops(plan, depot, stops)
        zoom_to_result(self.iface.mapCanvas(), routes_layer, stops_layer)
        text = plan_text(plan)
        self.show_problem(text) if plan.unassigned else self.show_success(text)


def plan_text(plan):
    """What the plan has, and which stops it leaves out."""
    parts = [tr(
        "fleet_done", vehicles=len(plan.routes),
        stops=sum(len(route.visits) for route in plan.routes),
        distance=format_distance(plan.distance_m),
        duration=format_duration(plan.driving_s, language()),
    )]
    if plan.tolls:
        priced = [route.tolls for route in plan.routes if route.tolls]
        items = [item for tolls in priced for item in tolls.get("items") or []]
        parts.append(tr("fleet_tolls", total=toll_total({**plan.tolls, "items": items})))
    if plan.idle:
        parts.append(tr("fleet_idle", numbers=", ".join(str(index + 1) for index in plan.idle)))
    unreachable = [index for index, no_road in plan.unassigned if no_road]
    left = len(plan.unassigned) - len(unreachable)
    if left:
        parts.append(tr("fleet_left", n=left))
    if unreachable:
        numbers = ", ".join(str(index + 1) for index in sorted(unreachable))
        parts.append(tr("fleet_unreachable", rows=numbers))
    return " ".join(parts)
