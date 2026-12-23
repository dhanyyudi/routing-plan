"""Snap to Road window: the roads nearest to one point."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QAbstractItemView, QHeaderView, QSpinBox, QTableWidget, QTableWidgetItem,
)

from ..core.core import client_for
from ..core.valhalla_client import locate_results
from ..i18n import tr
from .points import PointField
from .widgets import RoutingDialog, group, scroll_page, section


class LocateDialog(RoutingDialog):
    feature = "locate"
    title_key = "locate_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 540)
        self.resize(540, 600)
        self.add_compute(tr("locate_compute"), self._on_compute)

    def build_body(self):
        self.point = PointField(self)
        self._mode_section = group(tr("vehicle_label"), self.mode_group)
        self.count_spin = QSpinBox()
        self.count_spin.setRange(1, 10)

        self.result_table = QTableWidget(0, 3)
        self.result_table.setHorizontalHeaderLabels(
            [tr("col_name"), tr("col_distance"), tr("col_road_class")]
        )
        self.result_table.setMinimumHeight(140)
        self.result_table.setShowGrid(False)
        self.result_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.result_table.verticalHeader().hide()
        header = self.result_table.horizontalHeader()
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)

        return scroll_page(
            section(tr("locate_input_label"), self.point),
            self._mode_section,
            section(tr("locate_count"), self.count_spin),
            section(tr("result_label"), self.result_table),
        )

    def on_engine_changed(self):
        super().on_engine_changed()
        self._mode_section.setVisible(self.engine() != "osrm")

    def _on_compute(self):
        point, count = self.point.waypoint(), self.count_spin.value()
        engine, mode = self.engine(), self.mode_group.value()
        client = client_for(engine)

        def work():
            if engine == "osrm":
                return client.locate(point.lat, point.lon, count)
            response = client.locate([{"lat": point.lat, "lon": point.lon}], mode)
            return locate_results(response, count)

        self.run_task(
            tr("locate_loading"), work,
            lambda response: self._on_done(response, engine, point),
        )

    def _on_done(self, response, engine, point):
        from ..core.locate_renderer import build_input_marker_layer, build_locate_point_layer

        results = response["results"]
        self.result_table.setRowCount(len(results))
        for row, result in enumerate(results):
            cells = (
                result.get("name", ""), f"{result.get('distance_m', 0):.1f} m",
                result.get("road_class", ""),
            )
            for column, text in enumerate(cells):
                self.result_table.setItem(row, column, QTableWidgetItem(text))
        if not results:
            self.show_problem(tr("locate_no_results"))
            return
        build_locate_point_layer(response, engine)
        build_input_marker_layer(point.lat, point.lon)
        self.show_success(tr("locate_done", n=len(results)))
