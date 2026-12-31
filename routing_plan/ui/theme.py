"""Colours and Qt style sheet for the Routing Plan windows.

The light colours are the design tokens of the NusaRoad website. The dark
set keeps the same roles for QGIS's dark themes, which the website does not
have. ``colors()`` picks the set from the current QGIS palette.
"""

import os
from string import Template

from qgis.PyQt.QtWidgets import QApplication

_ICON_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "icons", "ui")

LIGHT = {
    "name": "light",
    "bg": "#F4F2EC",
    "surface": "#FFFFFF",
    "sunken": "#ECE9E1",
    "border": "#1C1C1E",
    "border_soft": "#D9D6CD",
    "border_muted": "#9C9AA3",
    "text": "#1C1C1E",
    "text_body": "#3A3A40",
    "text_muted": "#6A6870",
    "primary": "#A9C6E8",
    "primary_hover": "#BCD3EE",
    "on_primary": "#1C1C1E",
    "selected": "#1C1C1E",
    "on_selected": "#F4F2EC",
    "selected_shadow": "#A9C6E8",
    "shadow": "#1C1C1E",
    "focus": "#3E6FB0",
    "link": "#1F4670",
    "info": "#DCE8F6",
    "info_ink": "#1F4670",
    "warning": "#FBF1D2",
    "warning_ink": "#6B4E0A",
    "danger": "#FBEAE4",
    "danger_ink": "#8A2A12",
    "success": "#DFEEE2",
    "success_ink": "#1F5A35",
}

DARK = {
    "name": "dark",
    "bg": "#1C1C1E",
    "surface": "#2A2A2E",
    "sunken": "#141416",
    "border": "#8C8993",
    "border_soft": "#45434B",
    "border_muted": "#6A6870",
    "text": "#F4F2EC",
    "text_body": "#D9D6CD",
    "text_muted": "#B0ADB7",
    "primary": "#A9C6E8",
    "primary_hover": "#BCD3EE",
    "on_primary": "#1C1C1E",
    "selected": "#F4F2EC",
    "on_selected": "#1C1C1E",
    "selected_shadow": "#5F87B5",
    "shadow": "#5F87B5",
    "focus": "#A9C6E8",
    "link": "#A9C6E8",
    "info": "#22334A",
    "info_ink": "#CFE0F4",
    "warning": "#40361A",
    "warning_ink": "#F2DE9B",
    "danger": "#47251C",
    "danger_ink": "#F2B8A8",
    "success": "#20382A",
    "success_ink": "#BFDDC6",
}

MONO_FAMILIES = "'Menlo', 'Consolas', 'DejaVu Sans Mono', monospace"

_QSS = Template("""
QDialog, QWidget#rpPage, QWidget#rpDock { background: $bg; color: $text; }
QScrollArea, QScrollArea > QWidget > QWidget#rpPage { background: $bg; border: none; }
QLabel { background: transparent; color: $text; font-size: 13px; }
QLabel[role="title"] { font-size: 20px; font-weight: 700; }
QLabel[role="summary"] { font-size: 22px; font-weight: 700; }
QLabel[role="total"] { font-size: 16px; font-weight: 700; }
QLabel[role="section"] {
    color: $text_muted; font-family: $mono; font-size: 11px;
}
QLabel[role="value"] { font-weight: 600; }
QLabel[role="hint"] { color: $text_muted; font-size: 12px; }

QLabel[role="note"] {
    border: 2px solid $border_muted; border-radius: 10px;
    padding: 8px 12px; font-size: 12px;
}
QLabel[role="note"][kind="info"] { background: $info; color: $info_ink; border-color: $info_ink; }
QLabel[role="note"][kind="warning"] { background: $warning; color: $warning_ink; border-color: $warning_ink; }
QLabel[role="note"][kind="danger"] { background: $danger; color: $danger_ink; border-color: $danger_ink; }
QLabel[role="note"][kind="success"] { background: $success; color: $success_ink; border-color: $success_ink; }

QPushButton {
    background: $surface; color: $text; border: 2px solid $border;
    border-radius: 8px; padding: 5px 12px; font-size: 13px; font-weight: 600;
}
QPushButton:hover { background: $sunken; }
QPushButton:pressed { background: $border_soft; }
QPushButton:focus { border-color: $focus; }
QPushButton:disabled { background: $sunken; color: $text_muted; border: 2px dashed $border_muted; }

QPushButton[variant="primary"] {
    background: $primary; color: $on_primary; border-radius: 10px;
    padding: 9px 22px; font-size: 14px; font-weight: 700;
}
QPushButton[variant="primary"]:hover { background: $primary_hover; }
QPushButton[variant="primary"]:disabled { background: $sunken; color: $text_muted; }

QPushButton[variant="quiet"] {
    background: transparent; border: 2px solid transparent; color: $text_body; font-weight: 500;
}
QPushButton[variant="quiet"]:hover { background: $sunken; }
QPushButton[variant="quiet"]:focus { border-color: $focus; }
QPushButton[variant="quiet"]:disabled {
    background: transparent; color: $border_muted; border: 2px solid transparent;
}

QPushButton[variant="pill"] { border-radius: 15px; min-height: 16px; }
QPushButton[variant="pill"]:checked { background: $selected; color: $on_selected; }
QPushButton[variant="pill"]:checked:focus { border-color: $focus; }

QPushButton[variant="info"] {
    background: transparent; border: 2px solid transparent; border-radius: 6px; padding: 0;
    image: url("$icons/info-$name.svg");
}
QPushButton[variant="info"]:hover { background: $border_soft; }
QPushButton[variant="info"]:focus { border-color: $focus; }

QFrame#rpSegments { background: $sunken; border: 2px solid $border; border-radius: 10px; }
QPushButton[variant="segment"] {
    background: transparent; border: 2px solid transparent; border-radius: 6px;
    color: $text_body; font-weight: 500; padding: 5px 8px;
}
QPushButton[variant="segment"]:checked {
    background: $surface; border-color: $border; color: $text; font-weight: 700;
}
QPushButton[variant="segment"]:focus { border-color: $focus; }

QLineEdit, QPlainTextEdit, QComboBox, QAbstractSpinBox {
    background: $surface; color: $text; border: 2px solid $border;
    border-radius: 8px; padding: 4px 8px; font-size: 13px; min-height: 20px;
    selection-background-color: $primary; selection-color: $on_primary;
}
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QAbstractSpinBox:focus { border-color: $focus; }
QLineEdit:disabled, QPlainTextEdit:disabled, QComboBox:disabled, QAbstractSpinBox:disabled {
    background: $sunken; color: $text_muted; border-color: $border_muted;
}
QComboBox::drop-down { border: none; width: 24px; }
QComboBox::down-arrow { image: url("$icons/chevron-down-$name.svg"); width: 12px; height: 12px; }
QComboBox QAbstractItemView {
    background: $surface; color: $text; border: 2px solid $border;
    selection-background-color: $primary; selection-color: $on_primary; outline: none;
}
QComboBox:hover { background: $sunken; }
QComboBox { combobox-popup: 0; }
QComboBox QAbstractItemView::item { background: $surface; min-height: 28px; padding: 0 8px; }
QComboBox QAbstractItemView::item:selected { background: $primary; color: $on_primary; }
QAbstractSpinBox { padding-right: 22px; }
QAbstractSpinBox::up-button, QAbstractSpinBox::down-button {
    subcontrol-origin: border; width: 20px; border: none; background: transparent;
}
QAbstractSpinBox::up-button { subcontrol-position: top right; margin-top: 3px; }
QAbstractSpinBox::down-button { subcontrol-position: bottom right; margin-bottom: 3px; }
QAbstractSpinBox::up-arrow { image: url("$icons/chevron-up-$name.svg"); width: 9px; height: 9px; }
QAbstractSpinBox::down-arrow, QDateTimeEdit::down-arrow {
    image: url("$icons/chevron-down-$name.svg"); width: 9px; height: 9px;
}
QDateTimeEdit::drop-down {
    subcontrol-origin: border; subcontrol-position: center right; width: 24px; border: none;
}

QCheckBox { background: transparent; color: $text; font-size: 13px; spacing: 10px; padding: 2px 0; }
QCheckBox:disabled { color: $text_muted; }
QCheckBox:focus { color: $focus; }
QCheckBox::indicator, QListWidget::indicator { width: 36px; height: 22px; }
QCheckBox::indicator:unchecked, QListWidget::indicator:unchecked {
    image: url("$icons/toggle-off-$name.svg");
}
QCheckBox::indicator:checked, QListWidget::indicator:checked {
    image: url("$icons/toggle-on-$name.svg");
}

QTableWidget, QListWidget {
    background: $surface; alternate-background-color: $surface; color: $text;
    border: 2px solid $border; border-radius: 10px; gridline-color: $border_soft;
    font-size: 13px; outline: none;
    selection-background-color: $primary; selection-color: $on_primary;
}
QTableWidget:focus, QListWidget:focus { border-color: $focus; }
QTableWidget::item { padding: 4px 6px; }
QListWidget::item { padding: 6px 8px; border-bottom: 1px solid $border_soft; }
QListWidget::item:selected { background: $primary; color: $on_primary; }
QTableWidget QLineEdit { border: none; border-radius: 0; padding: 0 4px; min-height: 0; }
QHeaderView { background: transparent; border: none; }
QHeaderView::section {
    background: $sunken; color: $text_muted; border: none;
    border-bottom: 2px solid $border; padding: 6px; font-family: $mono; font-size: 11px;
}
QTableCornerButton::section { background: $sunken; border: none; }

QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: $border_muted; border-radius: 3px; min-height: 28px; }
QScrollBar:horizontal { background: transparent; height: 10px; margin: 2px; }
QScrollBar::handle:horizontal { background: $border_muted; border-radius: 3px; min-width: 28px; }
QScrollBar::add-line, QScrollBar::sub-line { width: 0; height: 0; }
QScrollBar::add-page, QScrollBar::sub-page { background: transparent; }

QToolTip {
    background: $surface; color: $text; border: 1px solid $border;
    padding: 3px 4px; font-size: 12px;
}
""")


def is_dark():
    return QApplication.palette().window().color().lightness() < 128


def colors():
    return DARK if is_dark() else LIGHT


def stylesheet(palette=None):
    palette = palette or colors()
    # Qt needs forward slashes in url(), on Windows too.
    return _QSS.substitute(palette, mono=MONO_FAMILIES, icons=_ICON_DIR.replace(os.sep, "/"))


def apply_theme(widget):
    widget.setStyleSheet(stylesheet())


def add_hard_shadow(widget, color, offset):
    """Give ``widget`` the offset shadow without blur of the website."""
    from qgis.PyQt.QtGui import QColor
    from qgis.PyQt.QtWidgets import QGraphicsDropShadowEffect

    effect = QGraphicsDropShadowEffect(widget)
    effect.setBlurRadius(0)
    effect.setOffset(offset, offset)
    effect.setColor(QColor(color))
    widget.setGraphicsEffect(effect)
