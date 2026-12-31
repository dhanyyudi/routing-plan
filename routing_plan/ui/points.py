"""Point lists: the table, and points from files, layers and addresses."""

from dataclasses import replace

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QBrush, QColor
from qgis.PyQt.QtWidgets import (
    QAbstractItemView, QComboBox, QDoubleSpinBox, QFileDialog, QHBoxLayout,
    QHeaderView, QInputDialog, QMessageBox, QPlainTextEdit, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from ..core.valhalla_client import decode_polyline6, shape_points
from ..core.waypoint_loader import Waypoint
from ..i18n import tr
from .theme import colors
from .widgets import Dropdown, FlowLayout, button, label, section

# Each name uses one unit of the quota. Ask before a larger number.
ASK_ABOVE = 10


class PointTable(QTableWidget):
    """Read-only table of waypoints. ``points`` is the list it shows."""

    changed = pyqtSignal()

    def __init__(self, single_selection=False):
        super().__init__(0, 4)
        self.points = []
        self.setHorizontalHeaderLabels(["#", tr("col_name"), tr("col_lat"), tr("col_lon")])
        header = self.horizontalHeader()
        for column in (0, 2, 3):
            header.setSectionResizeMode(column, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setHighlightSections(False)
        header.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        self.verticalHeader().hide()
        self.verticalHeader().setDefaultSectionSize(32)
        self.setShowGrid(False)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        if single_selection:
            self.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)

    def set_points(self, points):
        self.points = list(points)
        self.setRowCount(len(self.points))
        palette = colors()
        for row, point in enumerate(self.points):
            errors = point.validate()
            texts = [str(row + 1), point.name or "", f"{point.lat:.6f}", f"{point.lon:.6f}"]
            for column, text in enumerate(texts):
                item = QTableWidgetItem(text)
                if column == 0:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                if errors:
                    item.setBackground(QBrush(QColor(palette["danger"])))
                    item.setForeground(QBrush(QColor(palette["danger_ink"])))
                    item.setToolTip("\n".join(errors))
                self.setItem(row, column, item)
        self.changed.emit()

    def invalid_rows(self):
        return [row for row, point in enumerate(self.points) if point.validate()]

    def selected_rows(self):
        return sorted({index.row() for index in self.selectionModel().selectedRows()})

    def remove_selected(self):
        rows = self.selected_rows()
        if rows:
            self.set_points(p for row, p in enumerate(self.points) if row not in rows)

    def move_selected(self, delta):
        rows = self.selected_rows()
        if not rows:
            return
        old, new = rows[0], rows[0] + delta
        if 0 <= new < len(self.points):
            self.points[old], self.points[new] = self.points[new], self.points[old]
            self.set_points(self.points)
            self.selectRow(new)


def points_from_file(parent):
    """Ask for a file and return its points, or None when cancelled."""
    from ..core import waypoint_loader

    path, _ = QFileDialog.getOpenFileName(
        parent, tr("load_points"), "", tr("points_file_filter"),
    )
    if not path:
        return None
    lower = path.lower()
    if lower.endswith(".xlsx"):
        return waypoint_loader.load_xlsx(path)
    if lower.endswith((".geojson", ".json")):
        return waypoint_loader.load_geojson(path)
    if lower.endswith(".kml"):
        return waypoint_loader.load_kml(path)
    return waypoint_loader.load_csv(path)


def vector_layers(line_only=False):
    from qgis.core import Qgis, QgsProject, QgsWkbTypes

    layers = [
        layer for layer in QgsProject.instance().mapLayers().values()
        if layer.type() == Qgis.LayerType.Vector
    ]
    if line_only:
        line = QgsWkbTypes.GeometryType.LineGeometry
        layers = [layer for layer in layers if layer.geometryType() == line]
    return layers


def points_from_layer(parent):
    """Ask for a project layer and return its points, or None when cancelled.

    Raises ``ValueError`` when the project has no vector layer.
    """
    from ..core.waypoint_loader import load_from_layer

    layers = vector_layers()
    if not layers:
        raise ValueError(tr("no_vector_layer"))
    names = [f"{i + 1}. {layer.name()}" for i, layer in enumerate(layers)]
    name, ok = QInputDialog.getItem(parent, tr("load_points"), tr("layer_label"), names, 0, False)
    return load_from_layer(layers[names.index(name)]) if ok else None


def add_addresses(dialog, table):
    dialog.search_address(lambda point: table.set_points([*table.points, point]), many=True)


def fill_names(dialog, table):
    """Give the points without a name the address of their location."""
    from ..core.core import client_for
    from ..core.geocoding import address_at, ask_all

    places = list(dict.fromkeys(
        (p.lat, p.lon) for p in table.points if not p.name and not p.validate()
    ))
    if not places:
        dialog.show_problem(tr("names_none"))
        return
    if len(places) > ASK_ABOVE and QMessageBox.question(
        dialog, tr("fill_names"), tr("names_many", n=len(places)),
    ) != QMessageBox.StandardButton.Yes:
        return
    client = client_for("nusaroad")

    def on_done(answers):
        names = {
            place: found[0].short_address()
            for place, found in answers.found.items() if isinstance(found, list) and found
        }
        # The user can change the table while the names come in.
        table.set_points([
            p if p.name else replace(p, name=names.get((p.lat, p.lon))) for p in table.points
        ])
        if answers.error:
            dialog.show_error(answers.error)
        elif len(names) < len(places):
            dialog.show_problem(tr("names_some", n=len(names), total=len(places)))
        else:
            dialog.show_success(tr("names_done", n=len(names)))

    dialog.run_queue(
        len(places),
        lambda wait, on_progress: ask_all(
            places, lambda place: address_at(client, place), wait, on_progress,
        ),
        on_done,
    )


def point_list(dialog, title, table):
    """``table`` under a title and the buttons that fill it."""
    def load(source):
        try:
            points = source(dialog)
        except Exception as e:
            dialog.show_problem(tr("load_failed", error=e))
            return
        if points is not None:
            table.set_points(points)

    table.setMinimumHeight(200)
    buttons = FlowLayout(spacing=4)
    for text, variant, callback in (
        (tr("add_from_map"), None, lambda: dialog.pick_on_map(
            lambda lat, lon: table.set_points([*table.points, Waypoint(lat=lat, lon=lon)])
        )),
        (tr("add_from_address"), None, lambda: add_addresses(dialog, table)),
        (tr("add_from_file"), None, lambda: load(points_from_file)),
        (tr("add_from_layer"), None, lambda: load(points_from_layer)),
        (tr("fill_names"), "quiet", lambda: fill_names(dialog, table)),
        (tr("remove"), "quiet", table.remove_selected),
        (tr("clear_all"), "quiet", lambda: table.set_points([])),
    ):
        widget = button(text, variant)
        widget.clicked.connect(callback)
        buttons.addWidget(widget)
    return section(title, buttons, table)


class PointField(QWidget):
    """Latitude and longitude of one point, with buttons to find it."""

    def __init__(self, dialog):
        super().__init__()
        self._name = None
        self.latitude = self._spin(90, "Lat ")
        self.longitude = self._spin(180, "Lon ")
        address_btn = button(tr("add_from_address"))
        address_btn.clicked.connect(lambda: dialog.search_address(
            lambda point: self.set_point(point.lat, point.lon, point.name)
        ))
        pick_btn = button(tr("pick_on_map"))
        pick_btn.clicked.connect(lambda: dialog.pick_on_map(self.set_point))
        self._name_label = label("", "hint")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        numbers, buttons = QHBoxLayout(), QHBoxLayout()
        for row in (numbers, buttons):
            row.setSpacing(8)
            layout.addLayout(row)
        numbers.addWidget(self.latitude, 1)
        numbers.addWidget(self.longitude, 1)
        buttons.addWidget(address_btn)
        buttons.addWidget(pick_btn)
        buttons.addStretch()
        layout.addWidget(self._name_label)
        for spin in (self.latitude, self.longitude):
            # The name belongs to the point that was found, not to a new number.
            spin.valueChanged.connect(lambda _: self._set_name(None))
        self.set_point(-6.2088, 106.8456)  # Jakarta

    @staticmethod
    def _spin(limit, prefix):
        spin = QDoubleSpinBox()
        spin.setRange(-limit, limit)
        spin.setDecimals(6)
        spin.setSingleStep(0.001)
        spin.setPrefix(prefix)
        # The default minimum is so wide that it pushes the button out of view.
        spin.setMinimumWidth(140)
        return spin

    def set_point(self, lat, lon, name=None):
        self.latitude.setValue(lat)
        self.longitude.setValue(lon)
        self._set_name(name)

    def _set_name(self, name):
        self._name = name
        self._name_label.setText(name or "")
        self._name_label.setVisible(bool(name))

    def waypoint(self):
        return Waypoint(
            lat=self.latitude.value(), lon=self.longitude.value(), name=self._name,
        )


class TraceSource(QWidget):
    """Choice of a line of points: last route, layer, file or polyline."""

    def __init__(self, core, kinds, line_only=False):
        super().__init__()
        self._core = core
        self._line_only = line_only
        self._file_points = None

        self.kind = Dropdown(
            tr("elev_source_label" if line_only else "match_source_label"),
            [(kind, tr(f"trace_{kind}")) for kind in kinds],
        )
        self.layer_combo = QComboBox()
        self._file_row = QWidget()
        file_layout = QHBoxLayout(self._file_row)
        file_layout.setContentsMargins(0, 0, 0, 0)
        file_btn = button(tr("choose_file"))
        file_btn.clicked.connect(self._choose_file)
        self._file_label = label("", "hint")
        file_layout.addWidget(file_btn)
        file_layout.addWidget(self._file_label, 1)
        self.polyline_edit = QPlainTextEdit()
        self.polyline_edit.setPlaceholderText(tr("polyline_placeholder"))
        self.polyline_edit.setMaximumHeight(80)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        self._editors = {
            "layer": self.layer_combo, "file": self._file_row, "polyline": self.polyline_edit,
        }
        for widget in (self.kind, *self._editors.values()):
            layout.addWidget(widget)
        self.kind.changed.connect(lambda _: self._show_editor())
        self._show_editor()

    def _show_editor(self):
        for kind, editor in self._editors.items():
            editor.setVisible(kind == self.kind.value())

    def showEvent(self, event):
        """List the layers that the project has now."""
        selected = self.layer_combo.currentData()
        self.layer_combo.clear()
        for layer in vector_layers(self._line_only):
            self.layer_combo.addItem(layer.name(), layer.id())
        if not self.layer_combo.count():
            self.layer_combo.addItem(tr("no_vector_layer"), "")
        self.layer_combo.setCurrentIndex(max(0, self.layer_combo.findData(selected)))
        super().showEvent(event)

    def _choose_file(self):
        try:
            points = points_from_file(self)
        except Exception as e:
            self._file_points = None
            self._file_label.setText(tr("load_failed", error=e))
            return
        if points is not None:
            self._file_points = points
            self._file_label.setText(tr("point_count", n=len(points)))

    def points(self):
        """Return ``[{"lat": ..., "lon": ...}]``. Raises ``ValueError`` with
        a message for the user when there are fewer than two points."""
        points = getattr(self, f"_{self.kind.value()}_trace")()
        if len(points) < 2:
            raise ValueError(tr("trace_empty"))
        return points

    def _route_trace(self):
        legs = (self._core._last_response or {}).get("trip", {}).get("legs", [])
        points = []
        for leg in legs:
            # A leg starts at the point where the one before it ends.
            points.extend(shape_points(leg.get("shape", ""))[1 if points else 0:])
        if not points:
            raise ValueError(tr("trace_no_route"))
        return points

    def _layer_trace(self):
        from qgis.core import QgsProject

        from ..core.waypoint_loader import load_trace_from_layer

        layer = QgsProject.instance().mapLayer(self.layer_combo.currentData() or "")
        if layer is None:
            raise ValueError(tr("no_vector_layer"))
        return load_trace_from_layer(layer)

    def _file_trace(self):
        return [{"lat": p.lat, "lon": p.lon} for p in self._file_points or []]

    def _polyline_trace(self):
        try:
            decoded = decode_polyline6(self.polyline_edit.toPlainText().strip())
        except IndexError:
            raise ValueError(tr("polyline_invalid")) from None
        return [{"lat": lat, "lon": lon} for lat, lon in decoded]
