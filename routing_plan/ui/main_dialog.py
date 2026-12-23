"""Route window: points, vehicle and options for one route."""

import json
from dataclasses import replace

from qgis.PyQt.QtCore import QDateTime
from qgis.PyQt.QtWidgets import (
    QCheckBox, QComboBox, QDateTimeEdit, QDoubleSpinBox, QFileDialog,
    QHBoxLayout, QMenu, QMessageBox,
)

from ..core.engine import base_costing
from ..core.settings import PluginSettings
from ..core.waypoint_loader import Waypoint
from ..i18n import tr
from .points import PointTable, points_from_file, points_from_layer
from .widgets import (
    FlowLayout, PillGroup, RoutingDialog, SegmentedTabs, button, form_rows,
    group, label, link, mode_items, scroll_page, section,
)

TIP_URL = "https://tiptap.gg/dhanypedia/tip"

INDONESIA_BBOX = {
    "lat_min": -11.5, "lat_max": 6.5,
    "lon_min": 94.5, "lon_max": 141.5,
}

AVOID_KEYS = ("motorway", "toll", "ferry", "track", "living_street")

# Lowest value of a preference spin box. It shows as "Default" and is not sent.
UNSET = -0.1


def in_indonesia(point):
    lat_ok = INDONESIA_BBOX["lat_min"] <= point.lat <= INDONESIA_BBOX["lat_max"]
    lon_ok = INDONESIA_BBOX["lon_min"] <= point.lon <= INDONESIA_BBOX["lon_max"]
    return lat_ok and lon_ok


def order_waypoints(points, start, end, roundtrip):
    """Put the start point first and the end point last.

    A round trip ends with a copy of the start point instead.
    """
    if roundtrip:
        middle = [p for i, p in enumerate(points) if i != start]
        return [points[start], *middle, replace(points[start])]
    middle = [p for i, p in enumerate(points) if i not in (start, end)]
    return [points[start], *middle, points[end]]


def _spin(minimum, maximum, value, suffix="", decimals=1, step=1.0):
    spin = QDoubleSpinBox()
    spin.setRange(minimum, maximum)
    spin.setDecimals(decimals)
    spin.setSingleStep(step)
    spin.setSuffix(suffix)
    spin.setValue(value)
    return spin


def _size_spin(maximum, suffix, decimals=2):
    spin = _spin(0.0, maximum, 0.0, suffix, decimals, 0.1)
    spin.setSpecialValueText(tr("default_value"))
    return spin


def _preference_spin():
    spin = _spin(UNSET, 1.0, UNSET, step=0.1)
    spin.setSpecialValueText(tr("default_value"))
    return spin


class MainDialog(RoutingDialog):
    feature = "route"
    title_key = "route_title"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(520, 600)
        self.resize(560, 720)

        reset_btn = button(tr("reset"), "quiet", tr("reset_tip"))
        reset_btn.clicked.connect(self._reset)
        self.add_action(reset_btn)

        preset_btn = button(tr("preset"), "quiet")
        menu = QMenu(preset_btn)
        menu.addAction(tr("preset_save")).triggered.connect(self._save_preset)
        menu.addAction(tr("preset_load")).triggered.connect(self._load_preset)
        # setMenu() would draw a second arrow over the text.
        preset_btn.clicked.connect(
            lambda: menu.popup(preset_btn.mapToGlobal(preset_btn.rect().topLeft()))
        )
        self.add_action(preset_btn)

        tip = label(link(TIP_URL, tr("tip_link")), "hint", wrap=False)
        tip.setOpenExternalLinks(True)
        self.add_action(tip)

        self.add_compute(tr("route_compute"), self._on_compute)

        self.mode_group.set_value(PluginSettings.get_default_costing())
        self._on_points_changed()

    # ── layout ──────────────────────────────────────────────────

    def build_body(self):
        tabs = SegmentedTabs()
        tabs.add_page(tr("tab_points"), self._build_points_page())
        tabs.add_page(tr("tab_vehicle"), self._build_vehicle_page())
        tabs.add_page(tr("tab_options"), self._build_options_page())
        self.tabs = tabs
        return tabs

    def _build_points_page(self):
        add_row = FlowLayout()
        for text, callback in (
            (tr("add_from_map"), lambda: self.pick_on_map(self._add_point)),
            (tr("add_from_file"), lambda: self._load(points_from_file)),
            (tr("add_from_layer"), lambda: self._load(points_from_layer)),
        ):
            add_btn = button(text)
            add_btn.clicked.connect(callback)
            add_row.addWidget(add_btn)

        self.table = PointTable(single_selection=True)
        self.table.setMinimumHeight(190)
        self.table.changed.connect(self._on_points_changed)
        self.table.itemSelectionChanged.connect(self._update_row_buttons)

        row = QHBoxLayout()
        row.setSpacing(4)
        self.count_label = label("", "hint", wrap=False)
        row.addWidget(self.count_label)
        row.addStretch()
        self.up_btn = button("↑", "quiet", tr("move_up"))
        self.up_btn.clicked.connect(lambda: self.table.move_selected(-1))
        self.down_btn = button("↓", "quiet", tr("move_down"))
        self.down_btn.clicked.connect(lambda: self.table.move_selected(1))
        self.remove_btn = button(tr("remove"), "quiet")
        self.remove_btn.clicked.connect(self.table.remove_selected)
        self.clear_btn = button(tr("clear_all"), "quiet")
        self.clear_btn.clicked.connect(lambda: self.table.set_points([]))
        for widget in (self.up_btn, self.down_btn, self.remove_btn, self.clear_btn):
            row.addWidget(widget)

        self.start_combo = QComboBox()
        self.end_combo = QComboBox()
        self.roundtrip_check = QCheckBox(tr("roundtrip"))
        self.roundtrip_check.toggled.connect(lambda on: self.end_combo.setEnabled(not on))
        self.optimized_check = QCheckBox(tr("optimize_order"))
        self.optimize_note = label(tr("optimize_nusaroad"), "hint")

        return scroll_page(
            section(tr("points_label"), add_row, self.table, row),
            section(
                tr("order_label"),
                form_rows((tr("start_from"), self.start_combo), (tr("end_at"), self.end_combo)),
                self.roundtrip_check, self.optimized_check, self.optimize_note,
            ),
        )

    def _build_vehicle_page(self):
        self.truck_height = _size_spin(10.0, " m")
        self.truck_width = _size_spin(10.0, " m")
        self.truck_length = _size_spin(30.0, " m")
        self.truck_weight = _size_spin(100.0, " t", decimals=1)
        self._truck_group = group(tr("vehicle_size"), form_rows(
            (tr("height"), self.truck_height), (tr("width"), self.truck_width),
            (tr("length"), self.truck_length), (tr("weight"), self.truck_weight),
        ))

        self.bike_type = PillGroup([
            (kind, tr(f"bike_{kind.lower()}")) for kind in ("Road", "Hybrid", "Cross", "Mountain")
        ])
        self.bike_speed = _spin(5.0, 50.0, 25.0, " km/h")
        self._bike_group = group(
            tr("bike_label"), self.bike_type, form_rows((tr("speed"), self.bike_speed)),
        )

        self.walk_speed = _spin(1.0, 15.0, 5.1, " km/h")
        self._walk_group = group(tr("walk_label"), form_rows((tr("speed"), self.walk_speed)))

        self.shortest = QCheckBox(tr("shortest"))
        self.use_living_streets = _preference_spin()
        self.use_tracks = _preference_spin()
        self._preference_group = group(
            tr("preference_label"), self.shortest,
            form_rows(
                (tr("use_living_streets"), self.use_living_streets),
                (tr("use_tracks"), self.use_tracks),
            ),
            label(tr("preference_hint"), "hint"),
        )

        self._mode_hint = label("", "hint")
        self.mode_group.changed.connect(lambda _: self._on_mode_changed())
        return scroll_page(
            section(tr("vehicle_label"), self.mode_group, self._mode_hint),
            self._truck_group, self._bike_group, self._walk_group, self._preference_group,
        )

    def _build_options_page(self):
        self._avoid_checks = {key: QCheckBox(tr(f"avoid_{key}")) for key in AVOID_KEYS}
        self._avoid_group = group(tr("avoid_label"), *self._avoid_checks.values())

        self.date_group = PillGroup([
            (0, tr("time_now")), (1, tr("time_depart")), (2, tr("time_arrive")),
        ])
        self.date_time_edit = QDateTimeEdit()
        self.date_time_edit.setCalendarPopup(True)
        self.date_time_edit.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.date_time_edit.setDateTime(QDateTime.currentDateTime().addSecs(3600))
        self.date_time_edit.hide()
        self.date_group.changed.connect(lambda kind: self.date_time_edit.setVisible(kind != 0))
        self._time_group = group(tr("time_label"), self.date_group, self.date_time_edit)

        self.lang_group = PillGroup([("id", "Bahasa Indonesia"), ("en", "English")])
        self.lang_group.set_value(PluginSettings.get_language())
        self.units_group = PillGroup([
            ("kilometers", tr("units_km")), ("miles", tr("units_miles")),
        ])
        self.units_group.set_value(PluginSettings.get_units())

        return scroll_page(
            self._avoid_group, self._time_group,
            section(tr("language"), self.lang_group),
            section(tr("units"), self.units_group),
        )

    # ── state ───────────────────────────────────────────────────

    def engine_hint(self, engine):
        return tr(f"hint_route_{engine}")

    def on_engine_changed(self):
        engine = self.engine()
        PluginSettings.set_engine(engine)
        super().on_engine_changed()
        # The OSRM client sends none of these options.
        self._avoid_group.setVisible(engine != "osrm")
        self._time_group.setVisible(engine != "osrm")
        self.optimize_note.setVisible(engine == "nusaroad")
        self._on_mode_changed()

    def _on_mode_changed(self):
        engine, mode = self.engine(), self.mode_group.value()
        base = base_costing(engine, mode)
        has_options = engine != "osrm"
        # Van and light truck have a fixed size in NusaRoad.
        self._truck_group.setVisible(has_options and mode == "truck")
        self._bike_group.setVisible(has_options and base == "bicycle")
        self._walk_group.setVisible(has_options and base == "pedestrian")
        self._preference_group.setVisible(
            has_options and base not in ("bicycle", "pedestrian")
        )
        fixed_size = mode in ("van", "light-truck-4t")
        self._mode_hint.setText(tr(f"size_{mode}") if fixed_size else "")
        self._mode_hint.setVisible(fixed_size)

    def _on_points_changed(self):
        points = self.table.points
        enough = len(points) >= 2
        self.count_label.setText(
            tr("point_count", n=len(points)) if enough else tr("need_two_points")
        )
        self._refresh_order_combos()
        self._update_row_buttons()
        invalid = self.table.invalid_rows()
        if invalid:
            self.show_problem(tr("invalid_points", rows=", ".join(str(r + 1) for r in invalid)))
        else:
            self.status.show_message("")
        self.compute_btn.setEnabled(enough and not invalid)

    def _refresh_order_combos(self):
        points = self.table.points
        count = len(points)
        grew = count > self.end_combo.count()
        for combo, fallback in ((self.start_combo, 0), (self.end_combo, count - 1)):
            previous = combo.currentData()
            combo.clear()
            for i, point in enumerate(points):
                combo.addItem(f"{i + 1}. {point.name or tr('unnamed_point')}", i)
            keep = previous is not None and previous < count
            if combo is self.end_combo and grew:
                # A new last point becomes the end of the route.
                keep = False
            combo.setCurrentIndex(previous if keep else fallback)

    def _update_row_buttons(self):
        rows = self.table.selected_rows()
        self.up_btn.setEnabled(bool(rows) and rows[0] > 0)
        self.down_btn.setEnabled(bool(rows) and rows[0] < self.table.rowCount() - 1)
        self.remove_btn.setEnabled(bool(rows))
        self.clear_btn.setEnabled(self.table.rowCount() > 0)

    def _add_point(self, lat, lon):
        self.table.set_points([*self.table.points, Waypoint(lat=lat, lon=lon)])

    def _load(self, source):
        try:
            points = source(self)
        except Exception as e:
            self.show_problem(tr("load_failed", error=e))
            return
        if points is not None:
            self.table.set_points(points)

    # ── compute ─────────────────────────────────────────────────

    def _costing_options(self):
        """Valhalla ``costing_options`` for the choices in the window."""
        engine, mode = self.engine(), self.mode_group.value()
        if engine == "osrm":
            return None
        base = base_costing(engine, mode)
        options = {}

        if mode == "truck":
            for key, spin in (
                ("height", self.truck_height), ("width", self.truck_width),
                ("length", self.truck_length), ("weight", self.truck_weight),
            ):
                if spin.value() > 0:
                    options[key] = spin.value()
        elif base == "bicycle":
            options["bicycle_type"] = self.bike_type.value()
            options["cycling_speed"] = self.bike_speed.value()
        elif base == "pedestrian":
            options["walking_speed"] = self.walk_speed.value()

        if base not in ("bicycle", "pedestrian"):
            if self.shortest.isChecked():
                options["shortest"] = True
            if self.use_living_streets.value() >= 0:
                options["use_living_streets"] = round(self.use_living_streets.value(), 1)
            if self.use_tracks.value() >= 0:
                options["use_tracks"] = round(self.use_tracks.value(), 1)

        # "Avoid" wins over a preference for the same kind of road.
        for key, option in (
            ("motorway", "use_highways"), ("toll", "use_tolls"), ("ferry", "use_ferry"),
            ("track", "use_tracks"), ("living_street", "use_living_streets"),
        ):
            if self._avoid_checks[key].isChecked():
                options[option] = 0.0
        return {base: options} if options else None

    def _confirm_outside_indonesia(self, points):
        """NusaRoad covers Indonesia only. Ask before sending other points."""
        outside = [
            f"{i + 1}. {p.name or tr('unnamed_point')}"
            for i, p in enumerate(points) if not in_indonesia(p)
        ]
        if not outside:
            return True
        listing = "\n".join(outside[:10])
        if len(outside) > 10:
            listing += "\n" + tr("and_more", n=len(outside) - 10)
        reply = QMessageBox.question(
            self, tr("outside_title"), tr("outside_body", points=listing),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return reply == QMessageBox.StandardButton.Yes

    def _on_compute(self):
        points = self.table.points
        start, end = self.start_combo.currentData(), self.end_combo.currentData()
        roundtrip = self.roundtrip_check.isChecked()
        if start == end and not roundtrip:
            self.show_problem(tr("start_equals_end"))
            return
        if self.engine() == "nusaroad" and not self._confirm_outside_indonesia(points):
            return

        date_time = None
        if self.engine() != "osrm" and self.date_group.value() != 0:
            date_time = {
                "type": self.date_group.value(),
                "value": self.date_time_edit.dateTime().toString("yyyy-MM-ddTHH:mm"),
            }

        PluginSettings.set_default_costing(self.mode_group.value())
        self.core.compute_route(
            order_waypoints(points, start, end, roundtrip),
            costing=self.mode_group.value(),
            costing_options=self._costing_options(),
            directions_options={
                "units": self.units_group.value(),
                "language": self.lang_group.value(),
            },
            optimized=self.optimized_check.isChecked(),
            date_time=date_time,
        )
        self.accept()

    # ── reset and presets ───────────────────────────────────────

    def _reset(self):
        self.table.set_points([])
        self._apply_preset({
            "language": PluginSettings.get_language(),
            "units": PluginSettings.get_units(),
        })
        self.date_time_edit.setDateTime(QDateTime.currentDateTime().addSecs(3600))

    def _preset(self):
        return {
            "costing": self.mode_group.value(),
            "optimized": self.optimized_check.isChecked(),
            "roundtrip": self.roundtrip_check.isChecked(),
            "avoid": {key: check.isChecked() for key, check in self._avoid_checks.items()},
            "truck_height": self.truck_height.value(),
            "truck_width": self.truck_width.value(),
            "truck_length": self.truck_length.value(),
            "truck_weight": self.truck_weight.value(),
            "bike_type": self.bike_type.value(),
            "bike_speed": self.bike_speed.value(),
            "walk_speed": self.walk_speed.value(),
            "use_living_streets": self.use_living_streets.value(),
            "use_tracks": self.use_tracks.value(),
            "shortest": self.shortest.isChecked(),
            "units": self.units_group.value(),
            "language": self.lang_group.value(),
            "date_type": self.date_group.value(),
        }

    def _apply_preset(self, preset):
        """Set every control from ``preset``; missing keys get the default."""
        first_mode = mode_items(self.engine())[0][0]
        self.mode_group.set_value(first_mode)
        self.mode_group.set_value(preset.get("costing", first_mode))
        self.optimized_check.setChecked(preset.get("optimized", False))
        self.roundtrip_check.setChecked(preset.get("roundtrip", False))
        avoid = dict(preset.get("avoid", {}))
        # Presets before 0.3.0 had a second key for the same Valhalla option.
        avoid["motorway"] = avoid.get("motorway", False) or avoid.get("trunk", False)
        for key, check in self._avoid_checks.items():
            check.setChecked(avoid.get(key, False))
        self.truck_height.setValue(preset.get("truck_height", 0.0))
        self.truck_width.setValue(preset.get("truck_width", 0.0))
        self.truck_length.setValue(preset.get("truck_length", 0.0))
        self.truck_weight.setValue(preset.get("truck_weight", 0.0))
        self.bike_type.set_value(preset.get("bike_type", "Road"))
        self.bike_speed.setValue(preset.get("bike_speed", 25.0))
        self.walk_speed.setValue(preset.get("walk_speed", 5.1))
        self.use_living_streets.setValue(preset.get("use_living_streets", UNSET))
        self.use_tracks.setValue(preset.get("use_tracks", UNSET))
        self.shortest.setChecked(preset.get("shortest", False))
        self.units_group.set_value(preset.get("units", "kilometers"))
        self.lang_group.set_value(preset.get("language", "id"))
        self.date_group.set_value(0)
        self.date_group.set_value(preset.get("date_type", 0))

    def _save_preset(self):
        path, _ = QFileDialog.getSaveFileName(self, tr("preset_save"), "", "JSON (*.json)")
        if not path:
            return
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self._preset(), f, indent=2)
        except OSError as e:
            self.show_problem(tr("preset_failed", error=e))
            return
        self.show_success(tr("preset_saved", path=path))

    def _load_preset(self):
        path, _ = QFileDialog.getOpenFileName(self, tr("preset_load"), "", "JSON (*.json)")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                self._apply_preset(json.load(f))
        except Exception as e:
            self.show_problem(tr("preset_failed", error=e))
            return
        self.show_success(tr("preset_loaded", path=path))
