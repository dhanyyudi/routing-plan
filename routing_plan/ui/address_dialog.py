"""Address window: find an address, check it on the map and use it as a point."""

from qgis.PyQt.QtCore import QSize, Qt
from qgis.PyQt.QtGui import QColor, QIcon, QPainter, QPixmap
from qgis.PyQt.QtWidgets import QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem

from ..core.core import client_for
from ..core.geocoding import MAX_TEXT, find_address, is_valid_text
from ..core.place_renderer import CONFIDENCE_COLORS
from ..core.waypoint_loader import Waypoint
from ..i18n import tr
from .widgets import RoutingDialog, button, label, link, scroll_page, section

# An area such as a city needs a wider view than one building.
AREA_SCALE = 50000
PLACE_SCALE = 5000


def data_credit():
    """The licences of the address data ask for this line."""
    widget = label(tr(
        "address_credit",
        osm=link("https://www.openstreetmap.org/copyright", "OpenStreetMap"),
        overture=link("https://docs.overturemaps.org/attribution/", "Overture Maps"),
    ), "hint")
    widget.setOpenExternalLinks(True)
    return widget


def confidence_icon(level):
    pixmap = QPixmap(12, 12)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor(CONFIDENCE_COLORS.get(level, "#8C8993")))
    painter.drawEllipse(1, 1, 10, 10)
    painter.end()
    return QIcon(pixmap)


class AddressDialog(RoutingDialog):
    feature = "geocode"
    title_key = "address_title"
    engine_key = "data_source_label"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(440, 520)
        self.resize(460, 700)
        self.add_compute(tr("address_use"), self._use)
        # Enter in the text field starts a search. It must not press this button too.
        self.compute_btn.setDefault(False)
        self.compute_btn.setAutoDefault(False)
        self._opener = None
        self._on_picked = None
        self._many = False
        self._tool = None
        self._previous_tool = None
        self._point = None

    def build_body(self):
        self.text = QLineEdit()
        self.text.setMaxLength(MAX_TEXT)
        self.text.setPlaceholderText(tr("address_placeholder"))
        self.text.setAccessibleName(tr("address_text"))
        self.text.returnPressed.connect(self._search)
        self.search_btn = button(tr("address_search"))
        self.search_btn.clicked.connect(self._search)
        row = QHBoxLayout()
        row.setSpacing(8)
        row.addWidget(self.text, 1)
        row.addWidget(self.search_btn)

        self.results = QListWidget()
        self.results.setMinimumHeight(180)
        self.results.setIconSize(QSize(12, 12))
        self.results.setWordWrap(True)
        self.results.setAccessibleName(tr("result_label"))
        self.results.currentItemChanged.connect(lambda item, _: self._show_place(item))
        self.results.itemDoubleClicked.connect(lambda _: self._use())
        return scroll_page(
            section(tr("address_text"), row, label(tr("address_hint"), "hint")),
            section(tr("result_label"), self.results, label(tr("address_drag"), "hint")),
            data_credit(),
        )

    def keyPressEvent(self, event):
        # Qt has a signal for Enter in a list, but not on macOS.
        enter = event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
        if enter and self.results.hasFocus():
            self._use()
        else:
            super().keyPressEvent(event)

    # ── opening and closing ─────────────────────────────────────

    def search_for(self, opener, on_picked, many):
        """``opener`` is the hidden window that gets the points."""
        if self._opener not in (None, opener):
            # The user started another search from a second window.
            self._opener.show()
        self._opener, self._on_picked, self._many = opener, on_picked, many
        self.compute_btn.setText(tr("address_add" if many else "address_use"))
        self._clear()
        self.status.show_message("")

    def done(self, result):
        """Runs for every way to close the window."""
        self._remove_marker()
        super().done(result)
        opener, self._opener = self._opener, None
        if opener is not None:
            opener.show()
            opener.raise_()
            opener.activateWindow()

    def _clear(self):
        self.text.clear()
        self.results.clear()
        self._point = None
        self._remove_marker()
        self.text.setFocus()

    # ── search ──────────────────────────────────────────────────

    def set_busy(self, busy):
        super().set_busy(busy)
        self.search_btn.setEnabled(not busy)

    def _search(self):
        from .map_marker import map_centre

        if not self.search_btn.isEnabled():
            return
        text = " ".join(self.text.text().split())
        if not is_valid_text(text):
            self.show_problem(tr("address_too_short"))
            return
        near = map_centre(self.iface.mapCanvas())
        client = client_for("nusaroad")
        self.run_task(
            tr("address_loading"), lambda: find_address(client, text, near), self._on_found,
        )

    def _on_found(self, places):
        if not self.isVisible():
            # The user closed the window before the answer came.
            return
        self.results.clear()
        self._point = None
        for place in places:
            details = " · ".join(filter(None, (
                tr(f"confidence_{place.confidence}") if place.confidence else "",
                tr(f"match_kind_{place.match}") if place.match else "",
            )))
            item = QListWidgetItem(confidence_icon(place.confidence), f"{place.label}\n{details}")
            item.setData(Qt.ItemDataRole.UserRole, place)
            self.results.addItem(item)
        if not places:
            self._remove_marker()
            self.show_problem(tr("address_none"))
            return
        if places[0].confidence == "low":
            self.show_problem(tr("address_low"))
        else:
            self.status.show_message(tr("address_check"), "info")
        self.results.setCurrentRow(0)
        self.results.setFocus()

    # ── the marker on the map ───────────────────────────────────

    def _show_place(self, item):
        if item is None:
            return
        place = item.data(Qt.ItemDataRole.UserRole)
        self._point = (place.lat, place.lon)
        self._marker_tool().show_at(
            place.lat, place.lon, AREA_SCALE if place.match == "area" else PLACE_SCALE,
        )

    def _marker_tool(self):
        """The tool that shows and moves the marker, active on the map."""
        from .map_marker import MarkerTool

        canvas = self.iface.mapCanvas()
        if self._tool is None:
            self._tool = MarkerTool(canvas)
            self._tool.moved.connect(self._on_moved)
        if canvas.mapTool() is not self._tool:
            self._previous_tool = canvas.mapTool()
            canvas.setMapTool(self._tool)
        return self._tool

    def _on_moved(self, lat, lon):
        self._point = (lat, lon)
        self.status.show_message(tr("address_moved"), "info")

    def _remove_marker(self):
        if self._tool is None:
            return
        tool, self._tool = self._tool, None
        canvas = self.iface.mapCanvas()
        if canvas.mapTool() is tool:
            if self._previous_tool is not None:
                canvas.setMapTool(self._previous_tool)
            else:
                canvas.unsetMapTool(tool)
        self._previous_tool = None
        tool.remove()

    # ── result ──────────────────────────────────────────────────

    def _use(self):
        item = self.results.currentItem()
        if item is None or self._point is None:
            self.show_problem(tr("address_choose"))
            return
        name = item.data(Qt.ItemDataRole.UserRole).short_name()
        lat, lon = self._point
        self._on_picked(Waypoint(lat=lat, lon=lon, name=name))
        if self._many:
            self._clear()
            self.show_success(tr("address_added", name=name))
        else:
            self.accept()
