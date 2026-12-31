import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent.parent))


class TestSettingsDefaults:
    def test_default_endpoints(self):
        from routing_plan.core.nusaroad_client import NUSAROAD_ENDPOINT
        from routing_plan.core.settings import DEFAULT_ENDPOINTS, DEFAULT_ENGINE
        assert DEFAULT_ENGINE == "nusaroad"
        assert DEFAULT_ENDPOINTS["nusaroad"] == NUSAROAD_ENDPOINT
        assert DEFAULT_ENDPOINTS["valhalla"] == "https://valhalla1.openstreetmap.de"

    def test_default_costing(self):
        from routing_plan.core.settings import DEFAULT_COSTING
        assert DEFAULT_COSTING == "auto"

    @pytest.mark.parametrize("locale, expected", [("id_ID", "id"), ("en_US", "en")])
    def test_directions_use_interface_language_until_user_chooses(self, monkeypatch, locale, expected):
        from routing_plan.core import settings
        from routing_plan.i18n import translator
        saved = {}
        monkeypatch.setattr(translator, "_instance", translator.Translator(locale=locale))
        monkeypatch.setattr(settings, "_settings", lambda: SimpleNamespace(
            value=saved.get, setValue=saved.__setitem__))
        assert settings.PluginSettings.get_language() == expected
        for choice in ("en", "id"):
            settings.PluginSettings.set_language(choice)
            assert settings.PluginSettings.get_language() == choice

    def test_default_units(self):
        from routing_plan.core.settings import DEFAULT_UNITS
        assert DEFAULT_UNITS == "kilometers"

    def test_default_timeout(self):
        from routing_plan.core.settings import TIMEOUT_SECONDS
        assert TIMEOUT_SECONDS == 60

    def test_prefix_is_routing_plan(self):
        from routing_plan.core.settings import PREFIX
        assert "routing_plan" in PREFIX
