"""Shared widgets for the Routing Plan windows."""

from html import escape

from qgis.PyQt.QtCore import QEvent, QPoint, QRect, QSize, Qt, pyqtSignal
from qgis.PyQt.QtGui import QFont
from qgis.PyQt.QtWidgets import (
    QButtonGroup, QComboBox, QDialog, QFormLayout, QFrame, QHBoxLayout, QLabel, QLayout,
    QListWidget, QListWidgetItem, QPushButton, QScrollArea, QSizePolicy, QStackedWidget,
    QStyledItemDelegate, QToolTip, QVBoxLayout, QWidget,
)

from ..core import auth
from ..core.engine import FEATURE_ENGINES, costings_for
from ..core.error_text import SETTINGS_ERRORS, describe_error
from ..core.settings import PluginSettings
from ..i18n import tr
from .theme import add_hard_shadow, apply_theme, colors

HEADING_HEIGHT = 18


def label(text, role, wrap=True):
    widget = QLabel(text)
    widget.setProperty("role", role)
    widget.setWordWrap(wrap)
    return widget


def section_label(text):
    """Small spaced capitals above a group of controls."""
    widget = label(text.upper(), "section")
    font = QFont(widget.font())
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.9)
    widget.setFont(font)
    # The same with and without a tip, so that controls side by side line up.
    widget.setMinimumHeight(HEADING_HEIGHT)
    return widget


class PrimaryButton(QPushButton):
    """The main button of a window. It loses its shadow while disabled."""

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.EnabledChange and self.graphicsEffect():
            self.graphicsEffect().setEnabled(self.isEnabled())


def button(text, variant=None, tooltip=None):
    widget = PrimaryButton(text) if variant == "primary" else QPushButton(text)
    widget.setAutoDefault(False)
    widget.setCursor(Qt.CursorShape.PointingHandCursor)
    if variant:
        widget.setProperty("variant", variant)
    if tooltip:
        widget.setToolTip(tooltip)
    if variant == "primary":
        widget.setAutoDefault(True)
        add_hard_shadow(widget, colors()["shadow"], 3)
    return widget


class InfoTip(QPushButton):
    """Small "i" beside a title. The explanation is in its tooltip, which also
    opens with a click or the space bar. Hidden while it has no text."""

    def __init__(self, name, text=""):
        super().__init__()
        self.setProperty("variant", "info")
        self.setAutoDefault(False)
        self.setFixedSize(22, HEADING_HEIGHT)
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(tr("tip_name", name=name))
        self.clicked.connect(lambda _: self._open())
        self.set_text(text)

    def set_text(self, text):
        self.setAccessibleDescription(text)
        # Qt wraps only rich text.
        self.setToolTip(f"<qt>{escape(text)}</qt>" if text else "")
        # Without a parent, Qt would open the icon as a window of its own.
        if self.parent() or not text:
            self.setVisible(bool(text))

    def _open(self):
        # Qt puts the text below this point, or above it at the end of the screen.
        # A text over the icon would take the pointer from it and then flicker.
        QToolTip.showText(self.mapToGlobal(QPoint(0, 4)), self.toolTip(), self)

    def event(self, event):
        # No delay: the pointer comes here only to read the text.
        if event.type() in (QEvent.Type.Enter, QEvent.Type.ToolTip):
            self._open()
            if event.type() == QEvent.Type.ToolTip:
                return True
        return super().event(event)


def heading(title, tip):
    """A title label with its ``InfoTip`` directly after the text."""
    title.setWordWrap(False)
    row = QHBoxLayout()
    row.setSpacing(2)
    row.addWidget(title)
    row.addWidget(tip)
    row.addStretch()
    return row


def section(title, *items, tip=None):
    """A titled group of widgets and layouts, stacked vertically. ``tip`` is
    an explanation, as text or as an ``InfoTip`` that changes later."""
    box = QVBoxLayout()
    box.setSpacing(8)
    if tip:
        tip = tip if isinstance(tip, InfoTip) else InfoTip(title, tip)
        box.addLayout(heading(section_label(title), tip))
    elif title:
        box.addWidget(section_label(title))
    for item in items:
        if isinstance(item, QLayout):
            box.addLayout(item)
        else:
            box.addWidget(item)
    return box


def group(title, *items, tip=None):
    """A ``section()`` in a widget, so that it can be hidden."""
    widget = QWidget()
    box = QVBoxLayout(widget)
    box.setContentsMargins(0, 0, 0, 0)
    box.addLayout(section(title, *items, tip=tip))
    return widget


def form_rows(*rows):
    """``(label, field)`` rows in one widget."""
    widget = QWidget()
    form = QFormLayout(widget)
    form.setContentsMargins(0, 0, 0, 0)
    form.setVerticalSpacing(8)
    form.setHorizontalSpacing(16)
    form.setFieldGrowthPolicy(QFormLayout.FieldGrowthPolicy.AllNonFixedFieldsGrow)
    for text, field in rows:
        form.addRow(text, field)
    return widget


class Note(QLabel):
    """Bordered message. ``kind`` is info, warning, danger or success."""

    def __init__(self, text="", kind="info"):
        super().__init__(text)
        self.setProperty("role", "note")
        self.setProperty("kind", kind)
        self.setWordWrap(True)
        self.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.setVisible(bool(text))

    def show_message(self, text, kind="info"):
        self.setText(text)
        self.setProperty("kind", kind)
        # Qt only re-reads property selectors after a re-polish.
        self.style().unpolish(self)
        self.style().polish(self)
        self.setVisible(bool(text))


class ResultList(QListWidget):
    """A list of results that shows each text in full, on as many lines as it needs."""

    # The padding of an item in the style sheet, plus the margin Qt adds to its text.
    SPACE = QSize(24, 14)

    def __init__(self):
        super().__init__()
        self.setWordWrap(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setAccessibleName(tr("result_label"))

    def show_results(self, rows):
        """``rows`` has ``(text, data, icon)``. The icon can be None."""
        self.clear()
        for text, data, icon in rows:
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, data)
            if icon is not None:
                item.setIcon(icon)
            self.addItem(item)
        self._fit()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._fit()

    def _fit(self):
        # With a style sheet, Qt does not count the padding when it wraps the
        # text, and then the last line of an item can be cut off.
        self.ensurePolished()
        for row in range(self.count()):
            item = self.item(row)
            icon = 0 if item.icon().isNull() else self.iconSize().width() + 8
            width = self.viewport().width() - self.SPACE.width() - icon
            text = self.fontMetrics().boundingRect(
                QRect(0, 0, width, 10000), int(Qt.TextFlag.TextWordWrap), item.text(),
            )
            item.setSizeHint(QSize(0, text.height() + self.SPACE.height()))


def link(href, text):
    return f'<a href="{href}" style="color: {colors()["link"]};">{text}</a>'


class FlowLayout(QLayout):
    """Lays widgets out in rows and wraps them to the available width."""

    def __init__(self, parent=None, spacing=8):
        super().__init__(parent)
        self._items = []
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(spacing)

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._arrange(QRect(0, 0, width, 0), dry_run=True)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._arrange(rect, dry_run=False)

    def sizeHint(self):
        return self.minimumSize()

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            size = size.expandedTo(item.minimumSize())
        margins = self.contentsMargins()
        return size + QSize(margins.left() + margins.right(), margins.top() + margins.bottom())

    def _arrange(self, rect, dry_run):
        margins = self.contentsMargins()
        area = rect.adjusted(margins.left(), margins.top(), -margins.right(), -margins.bottom())
        x, y, row_height = area.x(), area.y(), 0
        for item in self._items:
            hint = item.sizeHint()
            if x > area.x() and x + hint.width() > area.x() + area.width():
                x = area.x()
                y += row_height + self.spacing()
                row_height = 0
            if not dry_run:
                item.setGeometry(QRect(QPoint(x, y), hint))
            x += hint.width() + self.spacing()
            row_height = max(row_height, hint.height())
        return y + row_height - rect.y() + margins.bottom()


class Dropdown(QComboBox):
    """One choice from a list. Use ``PillGroup`` when there are only two."""

    changed = pyqtSignal(object)

    def __init__(self, name, items=()):
        super().__init__()
        self.setAccessibleName(name)
        # The default delegate ignores the item padding of the style sheet.
        self.setItemDelegate(QStyledItemDelegate(self))
        self._values = []
        self.set_items(items)
        self.currentIndexChanged.connect(lambda _: self.changed.emit(self.value()))

    def set_items(self, items):
        """Replace the choices. Keeps the current value when it still exists,
        else selects the first one. Always emits ``changed``."""
        wanted = self.value()
        self.blockSignals(True)
        self.clear()
        self._values = [value for value, _ in items]
        self.addItems([text for _, text in items])
        self.set_value(wanted)
        self.blockSignals(False)
        if self._values:
            self.changed.emit(self.value())

    def value(self):
        index = self.currentIndex()
        return self._values[index] if index >= 0 else None

    def set_value(self, value):
        if value in self._values:
            self.setCurrentIndex(self._values.index(value))

    def wheelEvent(self, event):
        # Let the page scroll. Otherwise the wheel changes the choice unseen.
        event.ignore()


class PillGroup(QWidget):
    """Two pills of which one is selected. Longer lists use ``Dropdown``."""

    changed = pyqtSignal(object)

    def __init__(self, items=()):
        super().__init__()
        self._layout = FlowLayout(self)
        # Room for the shadow of the selected pill.
        self._layout.setContentsMargins(0, 0, 3, 3)
        policy = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)
        policy.setHeightForWidth(True)
        self.setSizePolicy(policy)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._values = {}
        self.set_items(items)

    def set_items(self, items, selected=None):
        """Replace the pills. Selects ``selected``, else keeps the current
        value when it still exists, else the first one."""
        wanted = selected if selected is not None else self.value()
        for pill in self._values.values():
            self._group.removeButton(pill)
            self._layout.removeWidget(pill)
            pill.hide()
            pill.deleteLater()
        self._values = {}
        for value, text in items:
            pill = button(text, "pill")
            pill.setCheckable(True)
            pill.toggled.connect(lambda on, v=value, p=pill: self._on_toggled(v, p, on))
            self._group.addButton(pill)
            self._layout.addWidget(pill)
            self._values[value] = pill
        if self._values:
            self.set_value(wanted if wanted in self._values else next(iter(self._values)))
        self.updateGeometry()

    def value(self):
        for value, pill in self._values.items():
            if pill.isChecked():
                return value
        return None

    def set_value(self, value):
        if value in self._values:
            self._values[value].setChecked(True)

    def _on_toggled(self, value, pill, on):
        if on:
            add_hard_shadow(pill, colors()["selected_shadow"], 3)
            self.changed.emit(value)
        else:
            pill.setGraphicsEffect(None)


class SegmentedTabs(QWidget):
    """Tabs drawn as one bar of equal segments, above the page they open."""

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)
        bar = QFrame()
        bar.setObjectName("rpSegments")
        self._bar_layout = QHBoxLayout(bar)
        self._bar_layout.setContentsMargins(4, 4, 4, 4)
        self._bar_layout.setSpacing(4)
        layout.addWidget(bar)
        self._stack = QStackedWidget()
        layout.addWidget(self._stack, 1)
        self._group = QButtonGroup(self)
        self._group.setExclusive(True)

    def add_page(self, title, page):
        index = self._stack.addWidget(page)
        segment = button(title, "segment")
        segment.setCheckable(True)
        segment.setChecked(index == 0)
        segment.toggled.connect(lambda on, i=index: on and self._stack.setCurrentIndex(i))
        self._group.addButton(segment, index)
        self._bar_layout.addWidget(segment, 1)

    def set_current(self, index):
        self._group.button(index).setChecked(True)


def scroll_page(*sections):
    """A vertically scrolling page of ``section()`` layouts and widgets."""
    page = QWidget()
    page.setObjectName("rpPage")
    layout = QVBoxLayout(page)
    layout.setContentsMargins(0, 0, 8, 4)
    layout.setSpacing(18)
    for item in sections:
        if isinstance(item, QLayout):
            layout.addLayout(item)
        else:
            layout.addWidget(item)
    layout.addStretch()

    area = QScrollArea()
    area.setWidgetResizable(True)
    area.setFrameShape(QFrame.Shape.NoFrame)
    area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    area.setWidget(page)
    return area


def mode_items(engine):
    """(value, translated label) of the vehicles that ``engine`` offers."""
    return [(value, tr(f"mode_{value}")) for value, _ in costings_for(engine)]


def engine_items(feature):
    return [(engine, tr(f"engine_{engine}")) for engine in FEATURE_ENGINES[feature]]


def default_engine(feature):
    """The user's engine when it offers ``feature``, else the first that does."""
    engine = PluginSettings.get_engine()
    engines = FEATURE_ENGINES[feature]
    return engine if engine in engines else engines[0]


class RoutingDialog(QDialog):
    """Base window: title, engine choice, body, status message and buttons.

    Subclasses set ``feature`` and ``title_key``, build their controls in
    ``build_body()`` and add buttons with ``add_action()``.
    """

    feature = "route"
    title_key = ""
    engine_key = "engine_label"

    def __init__(self, iface, core):
        super().__init__(iface.mainWindow())
        self.iface = iface
        self.core = core
        self._map_tool = None
        self._queue = None
        self.setWindowTitle(tr(self.title_key))
        apply_theme(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(14)
        layout.addWidget(label(tr(self.title_key), "title"))

        engines = engine_items(self.feature)
        self.engine_group = Dropdown(tr(self.engine_key), engines)
        self.engine_group.set_value(default_engine(self.feature))
        self.engine_note = Note()
        self.engine_note.linkActivated.connect(self._on_link)
        source = [self.engine_group, self.engine_note]
        if len(engines) == 1:
            # Nothing to choose, so show the name only.
            self.engine_group.hide()
            source.insert(0, label(engines[0][1], "value"))
        self.engine_tip = InfoTip(tr(self.engine_key))
        layout.addLayout(section(tr(self.engine_key), *source, tip=self.engine_tip))

        self.mode_group = Dropdown(tr("vehicle_label"))
        layout.addWidget(self.build_body(), 1)

        self.status = Note()
        self.status.linkActivated.connect(self._on_link)
        layout.addWidget(self.status)

        self._buttons = QHBoxLayout()
        self._buttons.setContentsMargins(0, 0, 4, 4)
        self._buttons.setSpacing(8)
        layout.addLayout(self._buttons)

        self.engine_group.changed.connect(lambda _: self.on_engine_changed())
        self.on_engine_changed()

    # ── for subclasses ──────────────────────────────────────────

    def build_body(self):
        raise NotImplementedError

    def engine_hint(self, engine):
        """Extra text about ``engine`` for this feature, or an empty string."""
        return tr(f"hint_{self.feature}_nusaroad") if engine == "nusaroad" else ""

    def on_engine_changed(self):
        engine = self.engine()
        self.mode_group.set_items(mode_items(engine))
        self._update_engine_note()

    def add_action(self, widget):
        """Add a button on the left. Call before ``add_compute()``."""
        self._buttons.addWidget(widget)

    def add_compute(self, text, callback):
        """Add the Close button and the main button on the right."""
        self._buttons.addStretch()
        close_btn = button(tr("close"))
        close_btn.clicked.connect(self.reject)
        self._buttons.addWidget(close_btn)
        self.compute_btn = button(text, "primary")
        self.compute_btn.setDefault(True)
        self.compute_btn.clicked.connect(callback)
        self._buttons.addWidget(self.compute_btn)

    def showEvent(self, event):
        # The key, the server or the QGIS theme can change between two uses.
        apply_theme(self)
        self._update_engine_note()
        super().showEvent(event)

    # ── engine ──────────────────────────────────────────────────

    def engine(self):
        return self.engine_group.value()

    def _update_engine_note(self):
        engine = self.engine()
        note, tip, kind = "", "", "info"
        if engine == "nusaroad" and not auth.has_api_key():
            note = tr(f"demo_{self.feature}") + " " + link("settings", tr("enter_key"))
            # The demo has none of these.
            if self.feature in ("match", "fleet", "geocode_table"):
                kind = "warning"
        elif engine == "nusaroad" and self.feature == "match":
            # Most plans do not have this feature, so the text stays in view.
            note = self.engine_hint(engine)
        else:
            tip = self.engine_hint(engine)
        self.engine_note.show_message(note, kind)
        self.engine_tip.set_text(tip)

    def _on_link(self, href):
        if href == "stop":
            if self._queue is not None:
                self._queue.stop()
            return
        self.core.show_settings_dialog(self)
        self._update_engine_note()
        self.status.show_message("")

    # ── status ──────────────────────────────────────────────────

    def show_success(self, text):
        self.status.show_message(text, "success")

    def show_problem(self, text):
        self.status.show_message(text, "warning")

    def show_error(self, error):
        text = describe_error(error)
        if getattr(error, "kind", None) in SETTINGS_ERRORS:
            text += " " + link("settings", tr("open_settings"))
        self.status.show_message(text, "danger")

    # ── picking a point ─────────────────────────────────────────

    def pick_on_map(self, on_picked):
        """Hide the window, let the user click the map, then call
        ``on_picked(lat, lon)`` in WGS 84."""
        from qgis.gui import QgsMapToolEmitPoint

        from .map_marker import wgs84_transform

        canvas = self.iface.mapCanvas()
        previous = canvas.mapTool()
        self._map_tool = QgsMapToolEmitPoint(canvas)

        def clicked(point, _button):
            point = wgs84_transform(canvas).transform(point)
            on_picked(point.y(), point.x())
            canvas.setMapTool(previous) if previous else canvas.unsetMapTool(self._map_tool)

        def finished():
            # Also runs when the user picks another map tool instead.
            self.iface.messageBar().clearWidgets()
            self.show()
            self.raise_()

        self._map_tool.canvasClicked.connect(clicked)
        self._map_tool.deactivated.connect(finished)
        canvas.setMapTool(self._map_tool)
        self.hide()
        self.iface.messageBar().pushInfo("Routing Plan", tr("pick_hint"))

    def search_address(self, on_picked, many=False):
        """Hide the window and let the user find an address. Calls
        ``on_picked(Waypoint)`` for each point; with ``many`` the search stays
        open for the next one."""
        from .address_dialog import AddressDialog

        self.core.show_dialog(AddressDialog).search_for(self, on_picked, many)
        self.hide()

    # ── background work ─────────────────────────────────────────

    def run_task(self, description, work, on_done):
        """Run ``work()`` in the background, then ``on_done(result)``.

        ``work`` must not touch widgets. Failures show in the window.
        """
        from .tasks import FunctionTask

        self.status.show_message(description, "info")
        self._start(FunctionTask(description, work), on_done)

    def run_queue(self, total, work, on_done):
        """Like ``run_task()`` for many requests: the window shows how far the
        work is, with a link to stop it. ``on_done`` gets the answers so far.

        ``work(wait, on_progress)`` is a call of ``core/geocoding.py``.
        """
        from .tasks import QueueTask

        if self._queue is not None:
            return

        def show_progress(done, seconds):
            key = "queue_waiting" if seconds else "queue_progress"
            text = tr(key, done=done, total=total, seconds=seconds)
            self.status.show_message(text + " " + link("stop", tr("queue_stop")), "info")

        task = self._queue = QueueTask(tr("queue_progress", done=0, total=total), work)
        task.advanced.connect(show_progress)
        show_progress(0, 0)
        self._start(task, on_done)

    def set_busy(self, busy):
        self.compute_btn.setEnabled(not busy)

    def _start(self, task, on_done):
        from qgis.core import QgsApplication

        self.set_busy(True)

        def completed():
            self._queue = None
            self.set_busy(False)
            try:
                on_done(task.result)
            except Exception as e:
                self.show_error(e)

        def terminated():
            self._queue = None
            self.set_busy(False)
            if task.isCanceled():
                self.status.show_message("")
            else:
                self.show_error(task.error)

        task.taskCompleted.connect(completed)
        task.taskTerminated.connect(terminated)
        QgsApplication.taskManager().addTask(task)
