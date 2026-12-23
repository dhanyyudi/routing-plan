import sys
from pathlib import Path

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

    def test_default_language(self):
        from routing_plan.core.settings import DEFAULT_LANGUAGE
        assert DEFAULT_LANGUAGE == "en"

    def test_default_units(self):
        from routing_plan.core.settings import DEFAULT_UNITS
        assert DEFAULT_UNITS == "kilometers"

    def test_default_timeout(self):
        from routing_plan.core.settings import TIMEOUT_SECONDS
        assert TIMEOUT_SECONDS == 60

    def test_prefix_is_routing_plan(self):
        from routing_plan.core.settings import PREFIX
        assert "routing_plan" in PREFIX
