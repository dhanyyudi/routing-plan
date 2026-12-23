"""Elevation Profile window: heights along a route or a line."""

from qgis.PyQt.QtWidgets import QFileDialog, QSpinBox

from ..core.core import client_for
from ..i18n import tr
from .points import TraceSource
from .widgets import RoutingDialog, button, label, scroll_page, section


class ElevationDialog(RoutingDialog):
    feature = "elevation"
    title_key = "elev_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 440)
        self.resize(520, 500)
        self._response = None
        self.export_btn = button(tr("elev_export_csv"), "quiet")
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self._export_csv)
        self.add_action(self.export_btn)
        self.add_compute(tr("elev_compute"), self._on_compute)

    def build_body(self):
        self.trace = TraceSource(self.core, ("route", "layer", "polyline"), line_only=True)
        self.resample_spin = QSpinBox()
        self.resample_spin.setRange(0, 10000)
        self.resample_spin.setSingleStep(100)
        self.resample_spin.setSuffix(" m")
        self.resample_spin.setSpecialValueText(tr("elev_no_resample"))
        self.stats_label = label("", "summary")
        return scroll_page(
            section(tr("elev_source_label"), self.trace),
            section(tr("elev_resample"), self.resample_spin),
            self.stats_label,
        )

    def _on_compute(self):
        try:
            points = self.trace.points()
        except ValueError as e:
            self.show_problem(str(e))
            return
        client = client_for(self.engine())
        resample = self.resample_spin.value() or None
        self.run_task(
            tr("elev_loading"),
            lambda: client.height(shape=points, resample_distance=resample),
            self._on_done,
        )

    def _on_done(self, response):
        from ..core.elevation_renderer import build_elevation_table, compute_elevation_stats

        self._response = response
        self.export_btn.setEnabled(True)
        build_elevation_table(response)
        stats = compute_elevation_stats(response)
        self.stats_label.setText(
            f"{stats['min']}–{stats['max']} m · ↑ {stats['total_ascent']} m · "
            f"↓ {stats['total_descent']} m"
        )
        self.show_success(tr("elev_done"))

    def _export_csv(self):
        from ..core.exporter import export_elevation_csv

        path, _ = QFileDialog.getSaveFileName(self, tr("save_as"), "", "CSV (*.csv)")
        if not path:
            return
        try:
            export_elevation_csv(self._response, path)
        except OSError as e:
            self.show_problem(tr("save_failed", error=e))
            return
        self.show_success(tr("file_saved", path=path))
