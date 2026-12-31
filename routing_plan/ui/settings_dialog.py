"""Settings window: route source, API key, servers and defaults."""

from qgis.PyQt.QtWidgets import (
    QCheckBox, QDialog, QHBoxLayout, QLineEdit, QSpinBox, QVBoxLayout, QWidget,
)

from ..core import auth
from ..core.settings import DEFAULT_ENDPOINTS, PluginSettings
from ..i18n import tr
from .theme import apply_theme
from .widgets import (
    Dropdown, Note, PillGroup, button, engine_items, label, link, scroll_page, section,
)

KEYS_URL = "https://route.dhanypedia.com/app/keys"


class SettingsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("settings_title"))
        self.setMinimumSize(480, 520)
        self.resize(520, 600)
        apply_theme(self)
        self._remove_key = False
        self._build_ui()
        self._load_settings()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(14)
        layout.addWidget(label(tr("settings_title"), "title"))

        self.engine_group = Dropdown(tr("engine_label"), engine_items("route"))
        self.engine_group.changed.connect(lambda _: self._show_engine_settings())

        self.key_edit = QLineEdit()
        self.key_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.key_edit.textEdited.connect(lambda _: self._set_remove_key(False))
        self.remove_key_btn = button(tr("key_remove"), "quiet")
        self.remove_key_btn.clicked.connect(lambda: self._set_remove_key(True))
        key_row = QHBoxLayout()
        key_row.setSpacing(6)
        key_row.addWidget(self.key_edit, 1)
        key_row.addWidget(self.remove_key_btn)
        # A link in a tooltip cannot be clicked, so this line stays in view.
        key_create = label(tr("key_create", link=link(KEYS_URL, tr("key_link"))), "hint")
        key_create.setOpenExternalLinks(True)

        self.valhalla_edit = QLineEdit()
        self.valhalla_edit.setPlaceholderText(DEFAULT_ENDPOINTS["valhalla"])
        self.osrm_edit = QLineEdit()
        self.osrm_edit.setPlaceholderText(DEFAULT_ENDPOINTS["osrm"])
        data_hint = label(tr(
            "data_notice",
            osm=link("https://www.openstreetmap.org/copyright", "OpenStreetMap"),
            fix=link("https://www.openstreetmap.org/fixthemap", tr("fix_the_map")),
        ), "hint")
        data_hint.setOpenExternalLinks(True)

        self._engine_pages = {
            "nusaroad": self._page(tr("key_label"), key_row, key_create, tip=tr("key_hint")),
            "valhalla": self._page(
                tr("valhalla_url"), self.valhalla_edit, tip=tr("valhalla_hint"),
            ),
            "osrm": self._page(tr("osrm_url"), self.osrm_edit, tip=tr("osrm_hint")),
        }

        self.language_group = PillGroup([("id", "Bahasa Indonesia"), ("en", "English")])
        self.units_group = PillGroup([
            ("kilometers", tr("units_km")), ("miles", tr("units_miles")),
        ])
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(5, 300)
        self.timeout_spin.setSuffix(tr("seconds_suffix"))
        self.auto_clear_check = QCheckBox(tr("auto_clear_previous"))

        layout.addWidget(scroll_page(
            section(tr("engine_label"), self.engine_group, *self._engine_pages.values()),
            section(tr("language"), self.language_group),
            section(tr("units"), self.units_group),
            section(tr("timeout"), self.timeout_spin),
            section(tr("result_label"), self.auto_clear_check),
            label(tr("privacy_notice"), "hint"),
            data_hint,
        ), 1)

        self.status = Note()
        layout.addWidget(self.status)

        buttons = QHBoxLayout()
        buttons.setContentsMargins(0, 0, 4, 4)
        buttons.setSpacing(8)
        reset_btn = button(tr("reset_default"), "quiet")
        reset_btn.clicked.connect(self._reset)
        buttons.addWidget(reset_btn)
        buttons.addStretch()
        cancel_btn = button(tr("cancel"))
        cancel_btn.clicked.connect(self.reject)
        buttons.addWidget(cancel_btn)
        save_btn = button(tr("save"), "primary")
        save_btn.setDefault(True)
        save_btn.clicked.connect(self._save)
        buttons.addWidget(save_btn)
        layout.addLayout(buttons)

    @staticmethod
    def _page(title, *items, tip):
        page = QWidget()
        box = QVBoxLayout(page)
        box.setContentsMargins(0, 8, 0, 0)
        box.addLayout(section(title, *items, tip=tip))
        return page

    def _show_engine_settings(self):
        for engine, page in self._engine_pages.items():
            page.setVisible(engine == self.engine_group.value())

    def _set_remove_key(self, remove):
        self._remove_key = remove
        if remove:
            self.key_edit.clear()
        stored = auth.has_api_key() and not remove
        self.key_edit.setPlaceholderText(tr("key_stored") if stored else "vmm_…")
        self.remove_key_btn.setVisible(stored)

    def _load_settings(self):
        s = PluginSettings
        self.engine_group.set_value(s.get_engine())
        self.valhalla_edit.setText(s.get_endpoint_for("valhalla"))
        self.osrm_edit.setText(s.get_endpoint_for("osrm"))
        self.language_group.set_value(s.get_language())
        self.units_group.set_value(s.get_units())
        self.timeout_spin.setValue(s.get_timeout())
        self.auto_clear_check.setChecked(s.get_auto_clear_previous())
        self._set_remove_key(False)
        self._show_engine_settings()

    def _save(self):
        key = self.key_edit.text().strip()
        try:
            if key:
                auth.save_api_key(key)
            elif self._remove_key:
                auth.remove_api_key()
        except auth.KeyStorageError:
            self.status.show_message(tr("key_not_saved"), "danger")
            return

        s = PluginSettings
        s.set_engine(self.engine_group.value())
        s.set_endpoint_for("valhalla", self.valhalla_edit.text().strip())
        s.set_endpoint_for("osrm", self.osrm_edit.text().strip())
        s.set_language(self.language_group.value())
        s.set_units(self.units_group.value())
        s.set_timeout(self.timeout_spin.value())
        s.set_auto_clear_previous(self.auto_clear_check.isChecked())
        self.accept()

    def _reset(self):
        """Back to the defaults. The API key stays."""
        PluginSettings.reset_all()
        self._load_settings()
