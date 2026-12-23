"""Storage of the NusaRoad API key in the QGIS authentication database.

The key is encrypted with the QGIS master password. The plugin settings only
keep the id of the authentication configuration, never the key.
"""

from .settings import PluginSettings

CONFIG_NAME = "Routing Plan: NusaRoad API key"
AUTH_METHOD = "APIHeader"


class KeyStorageError(Exception):
    """The QGIS authentication database refused the key."""


def _manager():
    from qgis.core import QgsApplication
    return QgsApplication.authManager()


def has_api_key():
    """True when a key is stored. Does not ask for the master password."""
    authcfg = PluginSettings.get_nusaroad_authcfg()
    return bool(authcfg) and authcfg in _manager().configIds()


def save_api_key(key):
    """Store ``key``, replacing the one stored before."""
    from qgis.core import QgsAuthMethodConfig

    key = key.strip()
    if key.lower().startswith("bearer "):
        key = key[7:].strip()

    manager = _manager()
    if manager.isDisabled() or not manager.setMasterPassword(True):
        raise KeyStorageError("The QGIS authentication database is locked")

    config = QgsAuthMethodConfig(AUTH_METHOD)
    config.setName(CONFIG_NAME)
    config.setConfig("Authorization", f"Bearer {key}")

    if has_api_key():
        config.setId(PluginSettings.get_nusaroad_authcfg())
        stored = manager.updateAuthenticationConfig(config)
    else:
        config.setId(manager.uniqueConfigId())
        stored = manager.storeAuthenticationConfig(config)
        # QGIS returns a (bool, config) tuple here.
        if isinstance(stored, tuple):
            stored = stored[0]
    if not stored:
        raise KeyStorageError("QGIS could not store the API key")
    PluginSettings.set_nusaroad_authcfg(config.id())


def remove_api_key():
    if has_api_key():
        _manager().removeAuthenticationConfig(PluginSettings.get_nusaroad_authcfg())
    PluginSettings.set_nusaroad_authcfg("")


def unlock():
    """Ask for the master password now, on the main thread.

    Requests run in a background task, where QGIS cannot show the password
    dialog safely.
    """
    if has_api_key():
        _manager().setMasterPassword(True)
