"""Nearby window: places of one type, or with one name, around a point."""

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import QComboBox, QLineEdit, QListWidget, QListWidgetItem, QSpinBox

from ..core import auth
from ..core.core import client_for
from ..core.geocoding import CATEGORIES, MAX_TEXT, is_valid_text, read_places
from ..i18n import tr
from .address_dialog import data_credit
from .points import PointField
from .widgets import PillGroup, RoutingDialog, form_rows, label, scroll_page, section

DEMO_PLACES = 20
MAX_PLACES = 50


class NearbyDialog(RoutingDialog):
    feature = "nearby"
    title_key = "nearby_title"
    engine_key = "data_source_label"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 600)
        self.resize(520, 740)
        self.add_compute(tr("nearby_compute"), self._on_compute)

    def build_body(self):
        self.centre = PointField(self)
        self.by = PillGroup([
            ("category", tr("nearby_by_category")), ("text", tr("nearby_by_text")),
        ])
        self.category = QComboBox()
        for value in CATEGORIES:
            self.category.addItem(tr(f"category_{value}"), value)
        self.category.setAccessibleName(tr("nearby_by_category"))
        self.text = QLineEdit()
        self.text.setMaxLength(MAX_TEXT)
        self.text.setPlaceholderText(tr("nearby_text_placeholder"))
        self.text.setAccessibleName(tr("nearby_by_text"))
        self.by.changed.connect(lambda _: self._update_search())
        self._update_search()

        self.radius = QSpinBox()
        self.radius.setRange(50, 5000)
        self.radius.setSingleStep(250)
        self.radius.setValue(1000)
        self.radius.setSuffix(" m")
        self.limit = QSpinBox()
        self.limit.setRange(1, MAX_PLACES)
        self.limit.setValue(DEMO_PLACES)

        self.results = QListWidget()
        self.results.setMinimumHeight(160)
        self.results.setWordWrap(True)
        self.results.setAccessibleName(tr("result_label"))
        self.results.currentItemChanged.connect(lambda item, _: self._show_place(item))
        return scroll_page(
            section(tr("nearby_centre"), self.centre),
            section(tr("nearby_what"), self.by, self.category, self.text),
            form_rows((tr("nearby_radius"), self.radius), (tr("nearby_limit"), self.limit)),
            section(tr("result_label"), self.results, label(tr("nearby_hint"), "hint")),
            data_credit(),
        )

    def _update_search(self):
        by_text = self.by.value() == "text"
        self.text.setVisible(by_text)
        self.category.setVisible(not by_text)

    def _update_engine_note(self):
        super()._update_engine_note()
        self.limit.setMaximum(MAX_PLACES if auth.has_api_key() else DEMO_PLACES)

    # ── compute ─────────────────────────────────────────────────

    def _on_compute(self):
        category, text = self.category.currentData(), None
        if self.by.value() == "text":
            category, text = None, " ".join(self.text.text().split())
            if not is_valid_text(text):
                self.show_problem(tr("address_too_short"))
                return
        centre, radius, limit = self.centre.waypoint(), self.radius.value(), self.limit.value()
        client = client_for("nusaroad")
        self.run_task(
            tr("nearby_loading"),
            lambda: read_places(client.nearby(
                centre.lat, centre.lon, category=category, text=text, radius_m=radius, limit=limit,
            )),
            self._on_done,
        )

    def _on_done(self, places):
        from ..core.place_renderer import NEARBY_LAYER_NAME, build_nearby_layer
        from ..core.route_renderer import remove_layers, zoom_to_result
        from ..core.settings import PluginSettings

        self.results.clear()
        if not places:
            self.show_problem(tr("nearby_none"))
            return
        for rank, place in enumerate(places, 1):
            item = QListWidgetItem(tr(
                "nearby_item", rank=rank, name=place.short_name(), distance=place.distance_m,
            ) + f"\n{place.label}")
            item.setData(Qt.ItemDataRole.UserRole, place)
            self.results.addItem(item)
        if PluginSettings.get_auto_clear_previous():
            remove_layers(NEARBY_LAYER_NAME)
        layer = build_nearby_layer(places)
        zoom_to_result(self.iface.mapCanvas(), layer)
        self.show_success(tr("nearby_done", n=len(places)))

    def _show_place(self, item):
        """Flash the place of a list row on the map."""
        if item is None:
            return
        from qgis.core import QgsCoordinateReferenceSystem, QgsGeometry, QgsPointXY

        place = item.data(Qt.ItemDataRole.UserRole)
        self.iface.mapCanvas().flashGeometries(
            [QgsGeometry.fromPointXY(QgsPointXY(place.lon, place.lat))],
            QgsCoordinateReferenceSystem("EPSG:4326"),
        )
