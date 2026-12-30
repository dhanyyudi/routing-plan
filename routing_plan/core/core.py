from .instruction_translator import translate_instruction
from .road_costs import build_toll_layer
from .route_renderer import (
    build_maneuvers_layer, build_route_layer, build_stops_layer, zoom_to_result,
)


def client_for(engine, vmm=None):
    """Build a client for ``engine``. Call this on the main thread: it can
    ask for the QGIS master password.

    ``vmm`` has the plate and toll price choices, for NusaRoad only.
    """
    from .settings import PluginSettings

    endpoint = PluginSettings.get_endpoint_for(engine)
    timeout = PluginSettings.get_timeout()
    if engine == "nusaroad":
        from . import auth
        from .nusaroad_client import NusaRoadClient
        auth.unlock()
        return NusaRoadClient(
            endpoint=endpoint, timeout=timeout,
            authcfg=PluginSettings.get_nusaroad_authcfg() if auth.has_api_key() else "",
            vmm=vmm,
        )
    if engine == "osrm":
        from .osrm_client import OSRMClient
        return OSRMClient(endpoint=endpoint, timeout=timeout)
    from .valhalla_client import ValhallaClient
    return ValhallaClient(endpoint=endpoint, timeout=timeout)


class ValhallaNavigatorCore:
    def __init__(self, iface):
        from .settings import PluginSettings

        self.iface = iface
        self._settings = PluginSettings
        PluginSettings.migrate()
        self.dock = None
        self._dialogs = {}
        self._last_response = None
        self._last_lang = "en"
        self._active_task = None
        self._progress_item = None
        self._error_item = None

    def show_dialog(self, dialog_class):
        """Show a feature window. Closing it keeps its contents, so a second
        call opens the same window again.

        The windows are not modal, because the user picks points on the map.
        """
        dialog = self._dialogs.get(dialog_class)
        if dialog is None:
            dialog = self._dialogs[dialog_class] = dialog_class(self.iface, self)
        dialog.show()
        dialog.raise_()
        dialog.activateWindow()
        return dialog

    def show_main_dialog(self):
        from ..ui.main_dialog import MainDialog
        return self.show_dialog(MainDialog)

    def search_address(self):
        """Find addresses and add them to the points of the route window."""
        from ..ui.points import add_addresses
        dialog = self.show_main_dialog()
        add_addresses(dialog, dialog.table)

    def show_settings_dialog(self, parent=None):
        from ..i18n import tr
        from ..ui.settings_dialog import SettingsDialog
        dlg = SettingsDialog(parent or self.iface.mainWindow())
        if dlg.exec():
            self.iface.messageBar().pushSuccess("Routing Plan", tr("settings_saved"))

    def compute_route(self, waypoints, costing=None, costing_options=None,
                      directions_options=None, optimized=False, date_time=None,
                      vmm=None):
        from ..i18n import tr
        self._last_lang = (directions_options or {}).get("language", "en")
        if costing is None:
            costing = self._settings.get_default_costing()
        from .route_task import RouteTask

        task = RouteTask(
            tr("calculating_route"),
            client_for(self._settings.get_engine(), vmm),
            waypoints,
            costing=costing,
            costing_options=costing_options,
            directions_options=directions_options,
            optimized=optimized,
            date_time=date_time,
        )
        task.taskCompleted.connect(lambda: self._on_task_completed(task))
        task.taskTerminated.connect(lambda: self._on_task_failed(task))

        self._active_task = task
        self._remove_message(self._error_item)
        self._error_item = None
        self._show_progress()

        from qgis.core import QgsApplication
        QgsApplication.taskManager().addTask(task)

    def _show_progress(self):
        from ..i18n import tr
        from qgis.core import Qgis
        from qgis.PyQt.QtWidgets import QProgressBar, QPushButton, QWidget, QHBoxLayout

        msg = self.iface.messageBar().createMessage("Routing Plan", tr("calculating_route"))
        progress_bar = QProgressBar()
        progress_bar.setMinimum(0)
        progress_bar.setMaximum(0)
        progress_bar.setFixedWidth(200)

        cancel_btn = QPushButton(tr("cancel"))
        cancel_btn.setFixedHeight(24)
        cancel_btn.clicked.connect(self._cancel_task)

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        layout.addWidget(progress_bar)
        layout.addWidget(cancel_btn)

        msg.layout().addWidget(container)
        self._progress_item = msg
        self.iface.messageBar().pushWidget(msg, Qgis.MessageLevel.Info)

    def _cancel_task(self):
        if self._active_task:
            self._active_task.cancel()
        self._clear_progress()

    def _remove_message(self, item):
        # The user can close a message. Then Qt deletes it, and a call with it fails.
        bar = self.iface.messageBar()
        if item is not None and item in bar.items():
            bar.popWidget(item)

    def _clear_progress(self):
        self._remove_message(self._progress_item)
        self._progress_item = None

    def _on_task_completed(self, task):
        from ..i18n import tr
        self._clear_progress()
        self._active_task = None
        if task.isCanceled():
            self.iface.messageBar().pushInfo("Routing Plan", tr("route_cancelled"))
            return
        if task.result_ok and task.response:
            self._on_route_done(task.response)
        else:
            self._on_task_failed(task)

    def _on_task_failed(self, task):
        from ..i18n import tr
        self._clear_progress()
        self._active_task = None
        if task.isCanceled():
            return
        error = task.error
        if error:
            self._show_error(error)
        else:
            self.iface.messageBar().pushCritical("Routing Plan", tr("route_failed"))

    def _clear_previous_routing_plan(self):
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

    def _on_route_done(self, response):
        from ..i18n import tr
        from .settings import PluginSettings

        if PluginSettings.get_auto_clear_previous():
            self._clear_previous_routing_plan()

        # Translate here, so the panel, the layers and the exports agree.
        for leg in response.get("trip", {}).get("legs", []):
            for maneuver in leg.get("maneuvers", []):
                maneuver["instruction"] = translate_instruction(
                    maneuver.get("instruction", ""), self._last_lang,
                )

        try:
            route_layer = build_route_layer(response)
            maneuvers_layer = build_maneuvers_layer(response)
            stops_layer = build_stops_layer(response)
            tolls_layer = build_toll_layer(response.get("trip", {}).get("tolls") or {})
        except Exception as e:
            from qgis.core import QgsMessageLog, Qgis
            QgsMessageLog.logMessage(
                f"Renderer error: {e}", "Routing Plan", Qgis.MessageLevel.Critical,
            )
            self.iface.messageBar().pushCritical("Routing Plan", tr("render_failed", error=str(e)))
            return

        if self.dock is None:
            from ..ui.directions_dock import DirectionsDock
            self.dock = DirectionsDock(self.iface)
        self._last_response = response
        self.dock.show(response, route_layer, maneuvers_layer, self._last_lang, tolls_layer)

        zoom_to_result(self.iface.mapCanvas(), route_layer, stops_layer)

    def _show_error(self, error):
        from ..i18n import tr
        from .error_text import SETTINGS_ERRORS, describe_error
        from qgis.PyQt.QtWidgets import QMessageBox, QPushButton
        from qgis.core import Qgis

        if error.kind == "no_route":
            QMessageBox.warning(
                self.iface.mainWindow(),
                tr("no_route_title"),
                tr("no_route_message", detail=error.message),
            )
            return

        bar = self.iface.messageBar()
        message = bar.createMessage("Routing Plan", describe_error(error))
        if error.kind in SETTINGS_ERRORS:
            open_btn = QPushButton(tr("open_settings"))
            open_btn.clicked.connect(lambda: self.show_settings_dialog())
            message.layout().addWidget(open_btn)
        level = Qgis.MessageLevel.Critical
        if error.kind in ("out_of_coverage", "rate_limited", "unavailable"):
            level = Qgis.MessageLevel.Warning
        self._error_item = message
        bar.pushWidget(message, level)

    def unload(self):
        if self._active_task:
            self._active_task.cancel()
        for dialog in self._dialogs.values():
            dialog.close()
            dialog.deleteLater()
        self._dialogs = {}
        if self.dock:
            self.dock.unload()
            self.dock = None
