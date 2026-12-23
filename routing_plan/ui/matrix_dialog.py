"""OD Matrix window: time and distance between many origins and destinations."""

from qgis.PyQt.QtWidgets import QCheckBox, QFileDialog, QHBoxLayout

from ..core.core import client_for
from ..core.waypoint_loader import Waypoint
from ..i18n import tr
from .points import PointTable, points_from_file, points_from_layer
from .widgets import FlowLayout, RoutingDialog, button, scroll_page, section


class MatrixDialog(RoutingDialog):
    feature = "matrix"
    title_key = "matrix_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(640, 580)
        self.resize(760, 680)
        self._result = None
        self.export_btn = button(tr("matrix_export_csv"), "quiet")
        self.export_btn.setEnabled(False)
        self.export_btn.clicked.connect(self._export_csv)
        self.add_action(self.export_btn)
        self.add_compute(tr("matrix_compute"), self._on_compute)

    def build_body(self):
        self.sources = PointTable()
        self.targets = PointTable()
        tables = QHBoxLayout()
        tables.setSpacing(16)
        tables.addLayout(self._point_list(tr("matrix_sources"), self.sources), 1)
        tables.addLayout(self._point_list(tr("matrix_targets"), self.targets), 1)

        self.draw_lines_check = QCheckBox(tr("matrix_draw_lines"))
        return scroll_page(
            section(tr("vehicle_label"), self.mode_group),
            tables,
            section(tr("result_label"), self.draw_lines_check),
        )

    def _point_list(self, title, table):
        table.setMinimumHeight(200)
        buttons = FlowLayout(spacing=4)
        for text, callback in (
            (tr("add_from_map"), lambda: self.pick_on_map(
                lambda lat, lon: table.set_points([*table.points, Waypoint(lat=lat, lon=lon)])
            )),
            (tr("add_from_file"), lambda: self._load(table, points_from_file)),
            (tr("add_from_layer"), lambda: self._load(table, points_from_layer)),
        ):
            add_btn = button(text)
            add_btn.clicked.connect(callback)
            buttons.addWidget(add_btn)
        for text, callback in (
            (tr("remove"), table.remove_selected),
            (tr("clear_all"), lambda: table.set_points([])),
        ):
            quiet_btn = button(text, "quiet")
            quiet_btn.clicked.connect(callback)
            buttons.addWidget(quiet_btn)
        return section(title, buttons, table)

    def _load(self, table, source):
        try:
            points = source(self)
        except Exception as e:
            self.show_problem(tr("load_failed", error=e))
            return
        if points is not None:
            table.set_points(points)

    def _on_compute(self):
        sources, targets = list(self.sources.points), list(self.targets.points)
        if not sources:
            self.show_problem(tr("matrix_no_sources"))
            return
        if not targets:
            self.show_problem(tr("matrix_no_targets"))
            return
        client, mode = client_for(self.engine()), self.mode_group.value()
        self.run_task(
            tr("matrix_loading"),
            lambda: client.matrix(sources, targets, mode),
            lambda response: self._on_done(response, sources, targets),
        )

    def _on_done(self, response, sources, targets):
        from ..core.matrix_renderer import build_matrix_lines, build_matrix_table

        self._result = (response, sources, targets)
        self.export_btn.setEnabled(True)
        build_matrix_table(response, sources, targets)
        if self.draw_lines_check.isChecked():
            build_matrix_lines(response, sources, targets)
        self.show_success(tr("matrix_done", n=len(response["sources_to_targets"])))

    def _export_csv(self):
        from ..core.exporter import export_matrix_csv

        path, _ = QFileDialog.getSaveFileName(self, tr("save_as"), "", "CSV (*.csv)")
        if not path:
            return
        try:
            export_matrix_csv(*self._result, path)
        except OSError as e:
            self.show_problem(tr("save_failed", error=e))
            return
        self.show_success(tr("file_saved", path=path))
