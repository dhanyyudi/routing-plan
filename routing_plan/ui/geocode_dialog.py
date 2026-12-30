"""Geocode window: find the address in each row of a table or a layer."""

from itertools import islice

from qgis.PyQt.QtCore import Qt
from qgis.PyQt.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem, QSpinBox,
)

from ..core import auth
from ..core.core import client_for
from ..core.geocoding import (
    answered_rows, geocode_all, guess_address_columns, is_valid_text, join_address, row_result,
)
from ..core.valhalla_client import ValhallaError
from ..i18n import tr
from .address_dialog import data_credit
from .points import vector_layers
from .widgets import RoutingDialog, button, form_rows, label, scroll_page, section

# The number of requests that the Free plan permits in one day.
DEFAULT_ROWS = 100


class GeocodeDialog(RoutingDialog):
    feature = "geocode_table"
    title_key = "table_title"
    engine_key = "data_source_label"

    def __init__(self, iface, core):
        super().__init__(iface, core)
        self.setMinimumSize(500, 600)
        self.resize(520, 740)
        self.add_compute(tr("table_compute"), self._on_compute)

    def build_body(self):
        self._file_layer = None
        self.source = QComboBox()
        self.source.setAccessibleName(tr("table_source"))
        self.source.currentIndexChanged.connect(lambda _: self._on_source_changed())
        file_btn = button(tr("choose_file"))
        file_btn.clicked.connect(self._choose_file)
        source_row = QHBoxLayout()
        source_row.setSpacing(8)
        source_row.addWidget(self.source, 1)
        source_row.addWidget(file_btn)

        self.columns = QListWidget()
        self.columns.setMinimumHeight(130)
        self.columns.setAccessibleName(tr("table_columns"))
        self.columns.itemChanged.connect(lambda _: self._update_example())
        self.suffix = QLineEdit()
        self.suffix.setPlaceholderText(tr("table_suffix_placeholder"))
        self.suffix.textChanged.connect(lambda _: self._update_example())
        self.example = label("", "hint")
        self.example.setTextFormat(Qt.TextFormat.PlainText)

        self.start = QSpinBox()
        self.start.setRange(1, 10_000_000)
        self.start.valueChanged.connect(lambda _: self._update_example())
        self.count = QSpinBox()
        self.count.setRange(1, 10_000)
        self.count.setValue(DEFAULT_ROWS)
        return scroll_page(
            section(tr("table_source"), source_row),
            section(
                tr("table_columns"), self.columns,
                form_rows((tr("table_suffix"), self.suffix)), self.example,
            ),
            section(
                tr("table_rows"),
                form_rows((tr("table_start"), self.start), (tr("table_count"), self.count)),
                label(tr("table_quota_hint"), "hint"),
            ),
            data_credit(),
        )

    # ── the table ───────────────────────────────────────────────

    def showEvent(self, event):
        # The project can have other layers since the last use.
        self._fill_sources()
        super().showEvent(event)

    def _fill_sources(self, selected=None):
        """List the file and the project layers, and keep the current choice."""
        wanted = selected or self.source.currentData()
        self.source.blockSignals(True)
        self.source.clear()
        layers = [self._file_layer] if self._file_layer else []
        for layer in (*layers, *vector_layers()):
            self.source.addItem(layer.name(), layer.id())
        self.source.setCurrentIndex(max(0, self.source.findData(wanted)))
        self.source.blockSignals(False)
        if self.source.currentData() != wanted or selected:
            self._on_source_changed()

    def _layer(self):
        from qgis.core import QgsProject

        layer_id = self.source.currentData()
        if self._file_layer is not None and self._file_layer.id() == layer_id:
            return self._file_layer
        return QgsProject.instance().mapLayer(layer_id) if layer_id else None

    def _choose_file(self):
        from pathlib import Path

        from qgis.core import QgsVectorLayer

        path, _ = QFileDialog.getOpenFileName(
            self, tr("table_source"), "", tr("table_file_filter"),
        )
        if not path:
            return
        # Without this option GDAL guesses if the first row has the names. It
        # is wrong when all columns are text.
        options = "layerid=0|option:HEADERS=" + (
            "YES" if path.lower().endswith(".csv") else "FORCE"
        )
        layer = QgsVectorLayer(f"{path}|{options}", Path(path).name, "ogr")
        if not layer.isValid():
            self.show_problem(tr("table_file_failed"))
            return
        self._file_layer = layer
        self.status.show_message("")
        self._fill_sources(selected=layer.id())

    def _on_source_changed(self):
        layer = self._layer()
        names = [field.name() for field in layer.fields()] if layer else []
        guessed = guess_address_columns(names)
        self.columns.blockSignals(True)
        self.columns.clear()
        for name in names:
            item = QListWidgetItem(name)
            item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsUserCheckable)
            item.setCheckState(
                Qt.CheckState.Checked if name in guessed else Qt.CheckState.Unchecked
            )
            self.columns.addItem(item)
        self.columns.blockSignals(False)
        self.start.setValue(1)
        self._update_example()

    def _chosen_columns(self):
        return [
            row for row in range(self.columns.count())
            if self.columns.item(row).checkState() == Qt.CheckState.Checked
        ]

    def _read_rows(self, count):
        """``(attributes, address)`` of the rows from the start row."""
        layer, chosen = self._layer(), self._chosen_columns()
        if layer is None or not chosen:
            return []
        first = self.start.value() - 1
        rows = []
        for feature in islice(layer.getFeatures(), first, first + count):
            attributes = feature.attributes()
            # An empty cell is a null QVariant, not None.
            cells = [
                attributes[index] if isinstance(attributes[index], (int, float, str)) else None
                for index in chosen
            ]
            rows.append((attributes, join_address(cells, self.suffix.text())))
        return rows

    def _update_example(self):
        rows = self._read_rows(1)
        self.example.setText(tr("table_example", address=rows[0][1]) if rows else "")

    # ── compute ─────────────────────────────────────────────────

    def _on_compute(self):
        if not auth.has_api_key():
            self.show_error(ValhallaError("needs_key", "/geocode_batch", ""))
            return
        layer = self._layer()
        if layer is None:
            self.show_problem(tr("table_no_source"))
            return
        if not self._chosen_columns():
            self.show_problem(tr("table_no_columns"))
            return
        first, rows = self.start.value(), self._read_rows(self.count.value())
        texts = [address for _, address in rows]
        total = len({text for text in texts if is_valid_text(text)})
        if not total:
            self.show_problem(tr("table_no_addresses"))
            return
        fields, name = layer.fields(), layer.name()
        client = client_for("nusaroad")
        self.run_queue(
            total,
            lambda wait, on_progress: geocode_all(client, texts, wait, on_progress),
            lambda answers: self._on_done(answers, fields, name, first, rows),
        )

    def _on_done(self, answers, fields, name, first, rows):
        from ..core.place_renderer import build_address_layer
        from ..core.route_renderer import zoom_to_result

        done = answered_rows([address for _, address in rows], answers)
        finished = done == len(rows)
        if not answers.found:
            self.show_error(answers.error) if answers.error else self.status.show_message("")
            return
        results = [
            (attributes, address, *row_result(address, answers))
            for attributes, address in rows[:done]
        ]
        places = [place for _, _, place, _ in results if place]
        layer = build_address_layer(fields, results, tr("table_layer", name=name))
        if places:
            zoom_to_result(self.iface.mapCanvas(), layer)
        text = tr(
            "table_done", found=len(places), rows=done,
            low=sum(place.confidence == "low" for place in places),
        )
        if finished:
            self.show_success(text)
            return
        self.start.setValue(first + done)
        text += " " + tr("table_continue", row=first + done)
        if answers.error:
            self.show_error(answers.error)
            text = self.status.text() + " " + text
        self.show_problem(text)
