import os

from functools import lru_cache

from qgis.PyQt.QtCore import QByteArray, Qt, QSize, QRect, QRectF
from qgis.PyQt.QtGui import QColor, QFont, QPainter, QPen
from qgis.PyQt.QtSvg import QSvgRenderer
from qgis.PyQt.QtWidgets import (
    QFrame, QScrollArea, QSizePolicy, QStyle, QStyledItemDelegate, QVBoxLayout,
    QWidget,
)

from ..core.maneuver_formatter import (
    format_distance,
    format_total_summary,
    icon_for_maneuver_type,
    icon_path,
)
from ..core.road_costs import (
    road_rules_text, toll_rows_html, toll_source_note, toll_title, toll_total,
    toll_warning,
)
from ..i18n import tr
from .theme import apply_theme, colors
from .widgets import FlowLayout, Note, button, label, section

ICON_ROLE = Qt.ItemDataRole.UserRole + 3


@lru_cache(maxsize=None)
def _glyph(name, ink):
    """Load a maneuver icon in the colour ``ink``."""
    with open(icon_path(name), encoding="utf-8") as f:
        svg = f.read().replace("currentColor", ink)
    return QSvgRenderer(QByteArray(svg.encode("utf-8")))


def draw_maneuver_icon(painter, rect, name, theme):
    """Draw a maneuver icon on a tile. The start is white and the end is
    yellow, as in the NusaRoad logo. Turns are blue."""
    fill, ink = {
        "depart": ("#FFFFFF", "#1C1C1E"),
        "arrive": ("#F2DE9B", "#1C1C1E"),
        "straight": (theme["surface"], theme["text"]),
    }.get(name, (theme["primary"], theme["on_primary"]))
    painter.setPen(QPen(QColor(theme["border"]), 1.5))
    painter.setBrush(QColor(fill))
    painter.drawRoundedRect(QRectF(rect).adjusted(1, 1, -1, -1), 10, 10)
    margin = rect.width() / 6
    _glyph(name, ink).render(painter, QRectF(rect).adjusted(margin, margin, -margin, -margin))


class DirectionItemDelegate(QStyledItemDelegate):
    """Draw one line of the directions:

        [icon]  Turn left onto Jl. Sudirman
                819 m
    """
    PADDING = 12
    ICON_SIZE = 36
    ITEM_HEIGHT = 60
    INSTRUCTION_PT = 13
    DISTANCE_PT = 10

    def paint(self, painter, option, index):
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Background
        theme = colors()
        text_color = QColor(theme["text"])
        muted_color = QColor(theme["text_muted"])
        if option.state & QStyle.StateFlag.State_Selected:
            painter.fillRect(option.rect, QColor(theme["primary"]))
            text_color = muted_color = QColor(theme["on_primary"])
        elif option.state & QStyle.StateFlag.State_MouseOver:
            painter.fillRect(option.rect, QColor(theme["sunken"]))

        # Subtle bottom border
        painter.setPen(QColor(theme["border_soft"]))
        painter.drawLine(option.rect.bottomLeft(), option.rect.bottomRight())

        # Icon
        icon_rect = QRect(
            option.rect.left() + self.PADDING,
            option.rect.top() + (option.rect.height() - self.ICON_SIZE) // 2,
            self.ICON_SIZE, self.ICON_SIZE,
        )
        draw_maneuver_icon(painter, icon_rect, index.data(ICON_ROLE) or "straight", theme)

        # Text area
        text_left = option.rect.left() + self.PADDING + self.ICON_SIZE + self.PADDING
        text_width = option.rect.right() - self.PADDING - text_left

        instruction = index.data(Qt.ItemDataRole.UserRole + 1) or ""
        distance = index.data(Qt.ItemDataRole.UserRole + 2) or ""

        center_y = option.rect.center().y()
        line_gap = 2

        # Instruction (regular, 13pt)
        instr_font = QFont(option.font)
        instr_font.setPointSize(self.INSTRUCTION_PT)
        painter.setFont(instr_font)
        painter.setPen(text_color)
        instr_height = painter.fontMetrics().height()
        instr_rect = QRect(text_left, center_y - instr_height - line_gap // 2, text_width, instr_height)
        elided = painter.fontMetrics().elidedText(instruction, Qt.TextElideMode.ElideRight, text_width)
        painter.drawText(instr_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, elided)

        # Distance (bold, 10pt, muted)
        if distance:
            dist_font = QFont(option.font)
            dist_font.setPointSize(self.DISTANCE_PT)
            dist_font.setBold(True)
            painter.setFont(dist_font)
            painter.setPen(muted_color)
            dist_height = painter.fontMetrics().height()
            dist_rect = QRect(text_left, center_y + line_gap // 2, text_width, dist_height)
            painter.drawText(dist_rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, distance)

        painter.restore()

    def sizeHint(self, option, index):
        return QSize(0, self.ITEM_HEIGHT)


class TollReceipt(QWidget):
    """Total toll price, the price of each section, and what is missing."""

    MAX_ROWS_HEIGHT = 170

    def __init__(self):
        super().__init__()
        self._title = label("", "hint")
        self._total = label("", "total")
        self._warning = Note()
        self._rows = label("", "hint")
        self._rows.setTextFormat(Qt.TextFormat.RichText)
        page = QWidget()
        page.setObjectName("rpPage")
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 8, 0)
        page_layout.addWidget(self._rows)
        self._area = QScrollArea()
        self._area.setWidgetResizable(True)
        self._area.setFrameShape(QFrame.Shape.NoFrame)
        self._area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self._area.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        self._area.setWidget(page)
        self._source = label("", "hint")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        for widget in (self._title, self._total, self._warning, self._area, self._source):
            layout.addWidget(widget)

    def show_tolls(self, tolls):
        """Show ``trip.tolls``, or hide when the route was not priced."""
        self.setVisible(tolls is not None)
        if tolls is None:
            return
        rows = toll_rows_html(tolls)
        self._title.setText(toll_title(tolls))
        self._total.setText(toll_total(tolls))
        self._warning.show_message(toll_warning(tolls), "warning")
        self._rows.setText(rows)
        self._area.setVisible(bool(rows))
        self._source.setText(toll_source_note(tolls))
        self._source.setVisible(bool(self._source.text()))
        self._fit_rows()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit_rows()

    def _fit_rows(self):
        """Give the rows the height they need, up to a limit."""
        height = self._rows.heightForWidth(max(self.width() - 8, 120))
        self._area.setFixedHeight(min(height, self.MAX_ROWS_HEIGHT))


class DirectionsDock:
    def __init__(self, iface):
        self.iface = iface
        self.plugin_dir = os.path.dirname(os.path.dirname(__file__))
        self.dock_widget = None
        self.list_widget = None
        self.header_label = None
        self.subheader_label = None
        self.export_html_btn = None
        self.export_geojson_btn = None
        self.export_kml_btn = None
        self.export_gpkg_btn = None
        self._maneuver_data = []
        self._last_response = None
        self._route_layer = None
        self._maneuvers_layer = None
        self._tolls_layer = None

    def show(self, response, route_layer=None, maneuvers_layer=None, lang="en",
             tolls_layer=None):
        from qgis.PyQt.QtCore import Qt

        self._last_response = response
        self._route_layer = route_layer
        self._maneuvers_layer = maneuvers_layer
        self._tolls_layer = tolls_layer
        self._lang = lang

        if self.dock_widget is None:
            self._build_ui()

        self._populate(response)
        self.iface.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, self.dock_widget)
        self.dock_widget.show()
        self.dock_widget.raise_()

    def hide(self):
        if self.dock_widget:
            self.dock_widget.hide()

    def _build_ui(self):
        from qgis.PyQt.QtWidgets import QDockWidget, QListWidget, QVBoxLayout, QWidget

        self.dock_widget = QDockWidget(tr("directions"), self.iface.mainWindow())
        self.dock_widget.setObjectName("RoutingPlanDirectionsDock")
        self.dock_widget.setMinimumWidth(260)
        self.dock_widget.resize(320, 600)

        main_widget = QWidget()
        main_widget.setObjectName("rpDock")
        # A plain QWidget paints no style sheet background without this.
        main_widget.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        apply_theme(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(12)

        self.header_label = label("", "summary")
        self.subheader_label = label("", "hint")
        self.rules_note = Note()
        self.toll_receipt = TollReceipt()

        self.export_html_btn = button("HTML", tooltip=tr("export_html_tip"))
        self.export_html_btn.clicked.connect(self._on_export_html)
        self.export_geojson_btn = button("GeoJSON", tooltip=tr("export_geojson_tip"))
        self.export_geojson_btn.clicked.connect(self._on_export_geojson)
        self.export_kml_btn = button("KML", tooltip=tr("export_kml_tip"))
        self.export_kml_btn.clicked.connect(self._on_export_kml)
        self.export_gpkg_btn = button("GPKG", tooltip=tr("export_gpkg_tip"))
        self.export_gpkg_btn.clicked.connect(self._on_export_gpkg)
        self.archive_btn = button(tr("archive"), "quiet", tr("archive_tip"))
        self.archive_btn.clicked.connect(self._on_archive)
        self.clear_route_btn = button(tr("clear_route"), "quiet", tr("clear_route_tip"))
        self.clear_route_btn.clicked.connect(self._on_clear_route)

        export_row = FlowLayout(spacing=6)
        for btn in (self.export_html_btn, self.export_geojson_btn, self.export_kml_btn,
                    self.export_gpkg_btn):
            export_row.addWidget(btn)
        route_row = FlowLayout(spacing=6)
        route_row.addWidget(self.archive_btn)
        route_row.addWidget(self.clear_route_btn)

        self.list_widget = QListWidget()
        self.list_widget.setMouseTracking(True)
        self.list_widget.setItemDelegate(DirectionItemDelegate(self.list_widget))
        self.list_widget.itemClicked.connect(self._on_item_clicked)

        layout.addWidget(self.header_label)
        layout.addWidget(self.subheader_label)
        layout.addWidget(self.rules_note)
        layout.addWidget(self.toll_receipt)
        layout.addLayout(section(tr("export_label"), export_row))
        layout.addWidget(self.list_widget, 1)
        layout.addLayout(route_row)

        self.dock_widget.setWidget(main_widget)

    def _populate(self, response):
        summary = format_total_summary(response, self._lang)
        self.header_label.setText(
            f"{summary['distance']} · {summary['duration']}"
        )

        leg_count = len(response.get("trip", {}).get("legs", []))
        waypoint_count = len(response.get("trip", {}).get("locations", []))
        self.subheader_label.setText(
            tr("route_summary", points=waypoint_count, legs=leg_count)
        )
        still_closed = (response.get("road_rules") or {}).get("metres")
        self.rules_note.show_message(
            road_rules_text(response), "warning" if still_closed else "info",
        )
        self.toll_receipt.show_tolls(response.get("trip", {}).get("tolls"))

        self._maneuver_data = []
        self.list_widget.clear()

        from ..core.route_renderer import decode_polyline6
        from qgis.PyQt.QtWidgets import QListWidgetItem

        for leg in response.get("trip", {}).get("legs", []):
            shape_str = leg.get("shape", "")
            coords = decode_polyline6(shape_str)
            for m in leg.get("maneuvers", []):
                instruction = m.get("instruction", "")
                length_m = m.get("length", 0)
                if response.get("trip", {}).get("units") == "miles":
                    length_m = length_m * 1609.34
                else:
                    length_m = length_m * 1000
                dist_text = format_distance(length_m) if length_m > 0 else ""

                item = QListWidgetItem()
                item.setData(ICON_ROLE, icon_for_maneuver_type(m.get("type", 0)))
                item.setData(Qt.ItemDataRole.UserRole + 1, instruction)
                item.setData(Qt.ItemDataRole.UserRole + 2, dist_text)
                item.setToolTip(f"{instruction}\n{dist_text}" if dist_text else instruction)

                self.list_widget.addItem(item)

                begin_idx = m.get("begin_shape_index", 0)
                if begin_idx < len(coords):
                    lat, lon = coords[begin_idx]
                elif coords:
                    lat, lon = coords[0]
                else:
                    lat, lon = None, None

                self._maneuver_data.append({
                    "lat": lat,
                    "lon": lon,
                    "instruction": instruction,
                    "distance": dist_text,
                })

    def _on_item_clicked(self, item):
        idx = self.list_widget.row(item)
        if not (0 <= idx < len(self._maneuver_data)):
            return
        data = self._maneuver_data[idx]
        if data["lat"] is None or data["lon"] is None:
            return

        from qgis.core import (
            QgsPointXY, QgsCoordinateTransform,
            QgsCoordinateReferenceSystem, QgsProject,
        )
        canvas = self.iface.mapCanvas()
        src_crs = QgsCoordinateReferenceSystem("EPSG:4326")
        dst_crs = canvas.mapSettings().destinationCrs()

        point = QgsPointXY(data["lon"], data["lat"])
        if src_crs != dst_crs:
            transform = QgsCoordinateTransform(src_crs, dst_crs, QgsProject.instance())
            point = transform.transform(point)

        canvas.setCenter(point)
        canvas.zoomScale(5000)
        canvas.refresh()

    def _on_export_html(self):
        from ..i18n import tr
        if not self._last_response:
            return
        path = self._save_dialog(tr("html_filter"))
        if not path:
            return
        try:
            from ..core.exporter import export_html
            template_path = os.path.join(self.plugin_dir, "templates", "directions.html")
            export_html(self._last_response, path, template_path)
            self.iface.messageBar().pushSuccess("Routing Plan", tr("html_saved", path=path))
        except Exception as e:
            self.iface.messageBar().pushCritical("Routing Plan", tr("export_html_failed", error=str(e)))

    def _on_export_geojson(self):
        from ..i18n import tr
        if not self._last_response:
            return
        path = self._save_dialog(tr("geojson_filter"))
        if not path:
            return
        try:
            from ..core.exporter import export_geojson
            export_geojson(self._last_response, path)
            self.iface.messageBar().pushSuccess("Routing Plan", tr("geojson_saved", path=path))
        except Exception as e:
            self.iface.messageBar().pushCritical("Routing Plan", tr("export_geojson_failed", error=str(e)))

    def _on_export_kml(self):
        from ..i18n import tr
        if not self._last_response:
            return
        path = self._save_dialog(tr("kml_filter"))
        if not path:
            return
        try:
            from ..core.exporter import export_kml
            export_kml(self._last_response, path)
            self.iface.messageBar().pushSuccess("Routing Plan", tr("kml_saved", path=path))
        except Exception as e:
            self.iface.messageBar().pushCritical("Routing Plan", tr("export_kml_failed", error=str(e)))

    def _on_export_gpkg(self):
        from ..i18n import tr
        if not self._route_layer or not self._maneuvers_layer:
            self.iface.messageBar().pushWarning("Routing Plan", tr("layer_not_available"))
            return
        path = self._save_dialog(tr("gpkg_filter"))
        if not path:
            return
        try:
            from ..core.exporter import export_geopackage
            export_geopackage(self._route_layer, self._maneuvers_layer, path, self._tolls_layer)
            self.iface.messageBar().pushSuccess("Routing Plan", tr("gpkg_saved", path=path))
        except Exception as e:
            self.iface.messageBar().pushCritical("Routing Plan", tr("export_gpkg_failed", error=str(e)))

    def _save_dialog(self, file_filter):
        from ..i18n import tr
        from qgis.PyQt.QtWidgets import QFileDialog
        path, _ = QFileDialog.getSaveFileName(
            self.dock_widget,
            tr("save_as"),
            "",
            file_filter,
        )
        return path if path else None

    def _on_archive(self):
        from qgis.core import QgsProject
        from datetime import datetime
        from qgis.PyQt.QtWidgets import QInputDialog

        project = QgsProject.instance()
        root = project.layerTreeRoot()
        group = root.findGroup("Routing Plan")
        if group is None:
            self.iface.messageBar().pushWarning("Routing Plan", tr("archive_empty"))
            return

        default_label = ""
        if self._last_response:
            locs = self._last_response.get("trip", {}).get("locations", [])
            if locs and locs[0].get("name"):
                default_label = locs[0]["name"][:20]

        timestamp = datetime.now().strftime("%H:%M")
        suggested = f"Routing Plan — {timestamp}"
        if default_label:
            suggested = f"Routing Plan — {timestamp} {default_label}"

        new_name, ok = QInputDialog.getText(
            self.dock_widget,
            tr("archive"),
            tr("archive_name"),
            text=suggested,
        )
        if not ok or not new_name.strip():
            return

        group.setName(new_name.strip())
        self.iface.messageBar().pushSuccess(
            "Routing Plan", tr("archive_done", name=new_name.strip()),
        )

    def _on_clear_route(self):
        from qgis.core import QgsProject

        project = QgsProject.instance()
        root = project.layerTreeRoot()
        group = root.findGroup("Routing Plan")
        if group is None:
            return

        layer_ids = [c.layer().id() for c in group.findLayers() if c.layer()]
        if layer_ids:
            project.removeMapLayers(layer_ids)
        root.removeChildNode(group)

        self.dock_widget.hide()
        self._last_response = None
        self._route_layer = None
        self._maneuvers_layer = None
        self._tolls_layer = None

    def unload(self):
        if self.dock_widget:
            self.iface.removeDockWidget(self.dock_widget)
            self.dock_widget.deleteLater()
            self.dock_widget = None
