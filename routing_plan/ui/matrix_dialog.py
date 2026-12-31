"""OD Matrix window: time and distance between many origins and destinations."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QCheckBox, QFileDialog, QHBoxLayout

from ..core.core import client_for
from ..i18n import tr
from .points import PointTable, point_list
from .road_rules import DepartureRules
from .widgets import RoutingDialog, button, group, scroll_page, section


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
        tables.addLayout(point_list(self, tr("matrix_sources"), self.sources), 1)
        tables.addLayout(point_list(self, tr("matrix_targets"), self.targets), 1)

        self.draw_lines_check = QCheckBox(tr("matrix_draw_lines"))
        self.road_rules = DepartureRules(self)
        choices = QHBoxLayout()
        choices.setSpacing(16)
        vehicle = group(tr("vehicle_label"), self.mode_group)
        choices.addWidget(vehicle, 1, Qt.AlignmentFlag.AlignTop)
        choices.addWidget(self.road_rules, 2, Qt.AlignmentFlag.AlignTop)
        return scroll_page(
            choices,
            tables,
            section(tr("result_label"), self.draw_lines_check),
        )

    def _on_compute(self):
        sources, targets = list(self.sources.points), list(self.targets.points)
        if not sources:
            self.show_problem(tr("matrix_no_sources"))
            return
        if not targets:
            self.show_problem(tr("matrix_no_targets"))
            return
        client = client_for(self.engine(), self.road_rules.vmm())
        mode, date_time = self.mode_group.value(), self.road_rules.date_time()
        # The OSRM client has no departure time.
        options = {"date_time": date_time} if date_time else {}
        self.run_task(
            tr("matrix_loading"),
            lambda: client.matrix(sources, targets, mode, **options),
            lambda response: self._on_done(response, sources, targets),
        )

    def _on_done(self, response, sources, targets):
        from ..core.matrix_renderer import build_matrix_lines, build_matrix_table
        from ..core.road_costs import road_rules_text

        self._result = (response, sources, targets)
        self.export_btn.setEnabled(True)
        build_matrix_table(response, sources, targets)
        if self.draw_lines_check.isChecked():
            build_matrix_lines(response, sources, targets)
        done = tr("matrix_done", n=len(response["sources_to_targets"]))
        self.show_success(" ".join(filter(None, (done, road_rules_text(response)))))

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
