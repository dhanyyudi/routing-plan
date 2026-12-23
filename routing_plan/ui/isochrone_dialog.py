"""Isochrones window: the area that can be reached from one point."""

from qgis.PyQt.QtWidgets import QDoubleSpinBox, QHBoxLayout, QSpinBox, QWidget

from ..core.core import client_for
from ..i18n import tr
from .points import PointField
from .widgets import FlowLayout, PillGroup, RoutingDialog, button, form_rows, label, scroll_page, section

# From the nearest contour to the farthest.
CONTOUR_COLORS = ("40bf40", "bfbf40", "bf8040", "bf4040")
DEFAULT_VALUES = (10, 20)
STEP = 10


class IsochroneDialog(RoutingDialog):
    feature = "isochrone"
    title_key = "iso_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 560)
        self.resize(520, 640)
        self.add_compute(tr("iso_compute"), self._on_compute)

    def build_body(self):
        self.origin = PointField(self)

        self.metric = PillGroup([
            ("time", tr("iso_metric_time")), ("distance", tr("iso_metric_distance")),
        ])
        self.metric.changed.connect(lambda _: self._update_suffix())

        values = QWidget()
        self._values_layout = FlowLayout(values)
        self._values = []
        for value in DEFAULT_VALUES:
            self._add_value(value)
        self.add_btn = button(tr("iso_add_contour"), "quiet")
        self.add_btn.clicked.connect(lambda: self._add_value(self._values[-1].value() + STEP))
        self.remove_btn = button(tr("iso_remove_contour"), "quiet")
        self.remove_btn.clicked.connect(self._remove_value)
        buttons = QHBoxLayout()
        buttons.addWidget(self.add_btn)
        buttons.addWidget(self.remove_btn)
        buttons.addStretch()
        self._update_suffix()
        self._update_buttons()

        self.denoise = QDoubleSpinBox()
        self.denoise.setRange(0.0, 1.0)
        self.denoise.setSingleStep(0.1)
        self.denoise.setDecimals(1)
        self.denoise.setValue(1.0)
        self.generalize = QSpinBox()
        self.generalize.setRange(0, 10000)
        self.generalize.setSingleStep(50)
        self.generalize.setSuffix(" m")
        self.generalize.setSpecialValueText(tr("default_value"))

        return scroll_page(
            section(tr("iso_origin"), self.origin),
            section(tr("vehicle_label"), self.mode_group),
            section(tr("iso_contours_label"), self.metric, values, buttons),
            section(
                tr("iso_shape_label"),
                form_rows(
                    (tr("iso_denoise"), self.denoise), (tr("iso_generalize"), self.generalize),
                ),
                label(tr("iso_shape_hint"), "hint"),
            ),
        )

    # ── contours ────────────────────────────────────────────────

    def _add_value(self, value):
        spin = QDoubleSpinBox()
        spin.setRange(0.1, 1000)
        spin.setDecimals(1)
        spin.setValue(value)
        spin.setMinimumWidth(110)
        self._values.append(spin)
        self._values_layout.addWidget(spin)
        self._update_suffix()
        self._update_buttons()

    def _remove_value(self):
        spin = self._values.pop()
        self._values_layout.removeWidget(spin)
        spin.deleteLater()
        self._update_buttons()

    def _update_suffix(self):
        suffix = tr("minutes_suffix") if self.metric.value() == "time" else " km"
        for spin in self._values:
            spin.setSuffix(suffix)

    def _update_buttons(self):
        if hasattr(self, "remove_btn"):
            self.add_btn.setEnabled(len(self._values) < len(CONTOUR_COLORS))
            self.remove_btn.setEnabled(len(self._values) > 1)

    def contours(self):
        """Contours for the request, from small to large without repeats."""
        values = sorted({spin.value() for spin in self._values})
        colors = CONTOUR_COLORS if len(values) > 2 else (CONTOUR_COLORS[0], CONTOUR_COLORS[-1])
        return [
            {self.metric.value(): value, "color": color}
            for value, color in zip(values, colors)
        ]

    # ── compute ─────────────────────────────────────────────────

    def _on_compute(self):
        origin = self.origin.waypoint()
        client = client_for(self.engine())
        mode, contours = self.mode_group.value(), self.contours()
        denoise = self.denoise.value()
        generalize = self.generalize.value() or None

        self.run_task(
            tr("iso_loading"),
            lambda: client.isochrone(
                {"lat": origin.lat, "lon": origin.lon}, mode, contours,
                denoise=denoise, generalize=generalize,
            ),
            self._on_done,
        )

    def _on_done(self, response):
        from ..core.isochrone_renderer import build_isochrone_layer
        from ..core.settings import PluginSettings

        if PluginSettings.get_auto_clear_previous():
            self._remove_previous()
        build_isochrone_layer(response, tr("iso_layer_name"))
        self.show_success(tr("iso_done"))

    @staticmethod
    def _remove_previous():
        from qgis.core import QgsProject

        project = QgsProject.instance()
        group = project.layerTreeRoot().findGroup("Routing Plan")
        if group:
            project.removeMapLayers([
                node.layer().id() for node in group.findLayers()
                if node.layer() and node.layer().name() == tr("iso_layer_name")
            ])
