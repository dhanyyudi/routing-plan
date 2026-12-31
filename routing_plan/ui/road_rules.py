"""Controls for the departure time, odd-even plates and toll prices."""

from qgis.PyQt.QtCore import QDateTime, Qt
from qgis.PyQt.QtWidgets import QCheckBox, QDateTimeEdit, QHBoxLayout, QVBoxLayout, QWidget

from ..core.road_costs import PLATES, TOLL_CLASSES, offers_plate, offers_tolls
from ..i18n import tr
from .widgets import Dropdown, InfoTip, group, heading, label

NOW, DEPART, ARRIVE = 0, 1, 2


def _stack(widget, *items):
    layout = QVBoxLayout(widget)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(8)
    for item in items:
        layout.addWidget(item)


class TimeField(QWidget):
    """Now, or a date and time."""

    def __init__(self, arrive=False):
        super().__init__()
        kinds = [(NOW, tr("time_now")), (DEPART, tr("time_depart"))]
        if arrive:
            kinds.append((ARRIVE, tr("time_arrive")))
        self.kind = Dropdown(tr("time_label"), kinds)
        self.edit = QDateTimeEdit()
        self.edit.setCalendarPopup(True)
        self.edit.setDisplayFormat("yyyy-MM-dd HH:mm")
        self.edit.hide()
        self.kind.changed.connect(lambda kind: self.edit.setVisible(kind != NOW))
        _stack(self, self.kind, self.edit)
        self.reset_time()

    def reset_time(self):
        self.edit.setDateTime(QDateTime.currentDateTime().addSecs(3600))

    def text(self):
        """The chosen time as the API writes it, or None for now."""
        if self.kind.value() == NOW:
            return None
        return self.edit.dateTime().toString("yyyy-MM-ddTHH:mm")

    def value(self):
        """A Valhalla ``date_time``, or None for now."""
        text = self.text()
        return {"type": self.kind.value(), "value": text} if text else None


def plate_items():
    """(value, label) of the plate choices. The first one is "ignore"."""
    return [("", tr("plate_off"))] + [(plate, tr(f"plate_{plate}")) for plate in PLATES]


class PlateField(Dropdown):
    def __init__(self):
        super().__init__(tr("plate_label"), plate_items())

    def titled(self):
        return group(tr("plate_label"), self, tip=tr("plate_hint"))

    def vmm(self):
        return {"plate": self.value()} if self.value() else {}


class DepartureRules(QWidget):
    """Departure time and plate of the Isochrones and OD Matrix windows.

    Only NusaRoad has the odd-even rule, so the other sources hide this.
    """

    def __init__(self, dialog):
        super().__init__()
        self._dialog = dialog
        self.time = TimeField()
        self.plate = PlateField()
        self._plate_group = self.plate.titled()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(16)
        for widget in (group(tr("time_label"), self.time), self._plate_group):
            row.addWidget(widget, 1, Qt.AlignmentFlag.AlignTop)
        # A new source also gives new vehicles, so this signal is enough.
        dialog.mode_group.changed.connect(lambda _: self._refresh())

    def _refresh(self):
        self.setVisible(self._dialog.engine() == "nusaroad")
        self._plate_group.setVisible(self._offers_plate())

    def _offers_plate(self):
        return offers_plate(self._dialog.engine(), self._dialog.mode_group.value())

    def vmm(self):
        return self.plate.vmm() if self._offers_plate() else {}

    def date_time(self):
        return self.time.value() if self._dialog.engine() == "nusaroad" else None


class RouteCosts(QWidget):
    """Plate and toll prices in the Route window."""

    def __init__(self):
        super().__init__()
        self.plate = PlateField()
        self.tolls = QCheckBox(tr("tolls_add"))
        self.toll_class = Dropdown(
            tr("toll_class_label"), [(0, tr("toll_class_auto")), *TOLL_CLASSES.items()],
        )
        class_name = tr("toll_class_label")
        self._class_group = group(
            None,
            heading(label(class_name, "hint"), InfoTip(class_name, tr("toll_class_hint"))),
            self.toll_class,
        )
        self._plate_group = self.plate.titled()
        self._toll_group = group(
            tr("tolls_label"), self.tolls, self._class_group, tip=tr("tolls_hint"),
        )
        _stack(self, self._plate_group, self._toll_group)
        self.layout().setSpacing(18)
        self._engine = self._mode = None
        self.tolls.toggled.connect(lambda _: self._refresh())

    def set_vehicle(self, engine, mode):
        self._engine, self._mode = engine, mode
        self._refresh()

    def _refresh(self):
        plate, tolls = offers_plate(self._engine, self._mode), offers_tolls(self._engine, self._mode)
        self.setVisible(plate or tolls)
        self._plate_group.setVisible(plate)
        self._toll_group.setVisible(tolls)
        self._class_group.setVisible(self._wants_class())

    def _wants_class(self):
        # The size of every other vehicle is fixed, so its class is too.
        return self._mode == "truck" and self.tolls.isChecked()

    def vmm(self):
        """The choices that the vehicle has, for the ``vmm`` block."""
        vmm = self.plate.vmm() if offers_plate(self._engine, self._mode) else {}
        if self.tolls.isChecked() and offers_tolls(self._engine, self._mode):
            vmm["tolls"] = True
            if self._wants_class() and self.toll_class.value():
                vmm["toll_class"] = self.toll_class.value()
        return vmm

    def preset(self):
        return {
            "plate": self.plate.value(),
            "tolls": self.tolls.isChecked(),
            "toll_class": self.toll_class.value(),
        }

    def apply_preset(self, preset):
        self.plate.set_value("")
        self.plate.set_value(preset.get("plate", ""))
        self.tolls.setChecked(preset.get("tolls", False))
        self.toll_class.set_value(0)
        self.toll_class.set_value(preset.get("toll_class", 0))
