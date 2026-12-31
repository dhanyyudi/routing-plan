"""Expansion window: the roads that Valhalla visits during a search."""

from qgis.PyQt.QtWidgets import QCheckBox

from ..core.core import client_for
from ..i18n import tr
from .points import PointField
from .widgets import Dropdown, RoutingDialog, group, scroll_page, section

PROPERTIES = ("duration", "distance", "cost", "edge_status")
ISOCHRONE_CONTOURS = [{"time": 15}]


class ExpansionDialog(RoutingDialog):
    feature = "expansion"
    title_key = "exp_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 560)
        self.resize(520, 640)
        self.add_compute(tr("exp_compute"), self._on_compute)

    def build_body(self):
        self.action = Dropdown(tr("exp_action"), [
            (action, tr(f"exp_action_{action}"))
            for action in ("route", "isochrone", "sources_to_targets")
        ])
        self.origin = PointField(self)
        self.destination = PointField(self)
        self.destination.set_point(-6.1754, 106.8272)
        self._destination_group = group(tr("exp_destination"), self.destination)
        self.action.changed.connect(
            lambda action: self._destination_group.setVisible(action != "isochrone")
        )
        self.skip_opposites_check = QCheckBox(tr("exp_skip_opposites"))
        self.skip_opposites_check.setChecked(True)
        self._property_checks = {name: QCheckBox(name) for name in PROPERTIES}
        for check in self._property_checks.values():
            check.setChecked(True)
        return scroll_page(
            section(tr("exp_action"), self.action),
            section(tr("iso_origin"), self.origin),
            self._destination_group,
            section(tr("vehicle_label"), self.mode_group),
            section(
                tr("exp_properties_label"), *self._property_checks.values(),
                self.skip_opposites_check,
            ),
        )

    def _on_compute(self):
        action = self.action.value()
        origin, destination = self.origin.waypoint(), self.destination.waypoint()
        arguments = {
            "action": action,
            "costing": self.mode_group.value(),
            "skip_opposites": self.skip_opposites_check.isChecked(),
            "expansion_properties": [
                name for name, check in self._property_checks.items() if check.isChecked()
            ],
        }
        if action == "route":
            arguments["locations"] = [origin, destination]
        elif action == "isochrone":
            arguments["locations"] = [origin]
            arguments["contours"] = ISOCHRONE_CONTOURS
        else:
            arguments["sources"] = [origin]
            arguments["targets"] = [destination]

        client = client_for(self.engine())
        self.run_task(tr("exp_loading"), lambda: client.expansion(**arguments), self._on_done)

    def _on_done(self, response):
        from ..core.expansion_renderer import build_expansion_layer

        build_expansion_layer(response)
        self.show_success(tr("exp_done"))
