from ..i18n import language

PREFIX = "routing_plan/"
DEFAULT_ENDPOINT_NUSAROAD = "https://routing-api.dhanypedia.com/v1"
# Public servers for light use. The Valhalla server is run by FOSSGIS:
# https://www.fossgis.de/arbeitsgruppen/osm-server/nutzungsbedingungen/
DEFAULT_ENDPOINT_VALHALLA = "https://valhalla1.openstreetmap.de"
DEFAULT_ENDPOINT_OSRM = "https://router.project-osrm.org"
DEFAULT_ENDPOINTS = {
    "nusaroad": DEFAULT_ENDPOINT_NUSAROAD,
    "valhalla": DEFAULT_ENDPOINT_VALHALLA,
    "osrm": DEFAULT_ENDPOINT_OSRM,
}
DEFAULT_ENGINE = "nusaroad"
DEFAULT_COSTING = "auto"
DEFAULT_UNITS = "kilometers"
TIMEOUT_SECONDS = 60

# Default server of versions before 0.3.0. It no longer exists.
RETIRED_VALHALLA_ENDPOINT = "https://valhalla.dhanypedia.it.com"


def _s(key):
    return PREFIX + key


def _settings():
    from qgis.core import QgsSettings
    return QgsSettings()


class PluginSettings:
    @staticmethod
    def migrate():
        """Move settings of versions before 0.3.0 off the retired server."""
        s = _settings()
        endpoint = (s.value(_s("endpoint_valhalla"), "") or "").rstrip("/")
        if endpoint and endpoint != RETIRED_VALHALLA_ENDPOINT:
            # The user has their own server. Before 0.3.0 Valhalla was the
            # default, so an unset engine meant Valhalla.
            if not s.contains(_s("engine")):
                s.setValue(_s("engine"), "valhalla")
            return
        s.remove(_s("endpoint_valhalla"))

    @staticmethod
    def get_nusaroad_authcfg():
        """Id of the QGIS authentication configuration with the API key."""
        return _settings().value(_s("nusaroad_authcfg"), "")

    @staticmethod
    def set_nusaroad_authcfg(authcfg):
        _settings().setValue(_s("nusaroad_authcfg"), authcfg)

    @staticmethod
    def get_engine():
        return _settings().value(_s("engine"), DEFAULT_ENGINE)

    @staticmethod
    def set_engine(name):
        _settings().setValue(_s("engine"), name)

    @staticmethod
    def get_endpoint():
        """Return the active engine's endpoint for backwards compat."""
        eng = PluginSettings.get_engine()
        return PluginSettings.get_endpoint_for(eng)

    @staticmethod
    def set_endpoint(url):
        """Set the active engine's endpoint for backwards compat."""
        eng = PluginSettings.get_engine()
        PluginSettings.set_endpoint_for(eng, url)

    @staticmethod
    def get_endpoint_for(engine):
        return _settings().value(_s(f"endpoint_{engine}"), "") or DEFAULT_ENDPOINTS[engine]

    @staticmethod
    def set_endpoint_for(engine, url):
        """Save the address of ``engine``. A default address is not saved, so
        that a later version can change the default."""
        url = url.rstrip("/")
        if url in ("", DEFAULT_ENDPOINTS[engine]):
            _settings().remove(_s(f"endpoint_{engine}"))
        else:
            _settings().setValue(_s(f"endpoint_{engine}"), url)

    @staticmethod
    def get_osrm_warning_shown():
        return _settings().value(_s("osrm_warning_shown"), False, type=bool)

    @staticmethod
    def set_osrm_warning_shown(val):
        _settings().setValue(_s("osrm_warning_shown"), bool(val))

    @staticmethod
    def get_default_costing():
        return _settings().value(_s("default_costing"), DEFAULT_COSTING)

    @staticmethod
    def set_default_costing(costing):
        _settings().setValue(_s("default_costing"), costing)

    @staticmethod
    def get_language():
        """Language of the directions. The default is the interface language."""
        return _settings().value(_s("language"), "") or language()

    @staticmethod
    def set_language(lang):
        _settings().setValue(_s("language"), lang)

    @staticmethod
    def get_units():
        return _settings().value(_s("units"), DEFAULT_UNITS)

    @staticmethod
    def set_units(units):
        _settings().setValue(_s("units"), units)

    @staticmethod
    def get_timeout():
        return int(_settings().value(_s("timeout"), TIMEOUT_SECONDS))

    @staticmethod
    def set_timeout(secs):
        _settings().setValue(_s("timeout"), int(secs))

    @staticmethod
    def get_auto_clear_previous():
        return _settings().value(_s("auto_clear_previous"), True, type=bool)

    @staticmethod
    def set_auto_clear_previous(val):
        _settings().setValue(_s("auto_clear_previous"), bool(val))

    @staticmethod
    def to_dict():
        return {
            "engine": PluginSettings.get_engine(),
            "endpoint_valhalla": PluginSettings.get_endpoint_for("valhalla"),
            "endpoint_osrm": PluginSettings.get_endpoint_for("osrm"),
            "default_costing": PluginSettings.get_default_costing(),
            "language": PluginSettings.get_language(),
            "units": PluginSettings.get_units(),
            "timeout": PluginSettings.get_timeout(),
        }

    @staticmethod
    def reset_all():
        s = _settings()
        for key in ["engine", "endpoint_valhalla", "endpoint_osrm",
                    "default_costing", "language", "units", "timeout"]:
            s.remove(_s(key))
