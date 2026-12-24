"""Odd-even plates and toll prices of NusaRoad.

The API returns toll prices in ``trip.tolls`` (and in each route of a
fleet). It never guesses a price: ``complete`` is false when a gate has no
price, and ``total`` is then only a part of the cost.
"""

from html import escape

from ..i18n import language, tr
from .engine import base_costing
from .maneuver_formatter import format_distance

TOLL_LAYER_NAME = "Toll prices"

# The API refuses the plate and the toll prices for all other vehicles.
PLATE_COSTINGS = frozenset({"auto", "truck"})
TOLL_COSTINGS = frozenset({"auto", "taxi", "bus", "truck"})

PLATES = ("odd", "even")
TOLL_CLASSES = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}


def offers_plate(engine, mode):
    return engine == "nusaroad" and base_costing(engine, mode) in PLATE_COSTINGS


def offers_tolls(engine, mode):
    return engine == "nusaroad" and base_costing(engine, mode) in TOLL_COSTINGS


def format_rupiah(amount):
    """``Rp478,500``, or ``Rp478.500`` in Indonesian."""
    text = f"Rp{amount:,.0f}"
    return text.replace(",", ".") if language() == "id" else text


def road_rules_text(response):
    """What the server did with the plate. Empty when no plate was sent."""
    rules = response.get("road_rules")
    if not rules:
        return ""
    if not rules["active"]:
        return tr("rules_off")
    if rules["metres"]:
        return tr("rules_left", distance=format_distance(rules["metres"]))
    return tr("rules_on")


def _gates(item):
    return " → ".join(gate for gate in (item.get("from"), item.get("to")) if gate)


def toll_title(tolls):
    toll_class = TOLL_CLASSES.get(tolls.get("class"))
    if not toll_class:
        return tr("toll_title")
    return f"{tr('toll_title')} · {tr('toll_class', name=toll_class)}"


def toll_total(tolls):
    """The total, marked as a minimum when a price is missing."""
    complete = tolls.get("complete", True)
    if not tolls.get("items"):
        return tr("toll_none") if complete else tr("toll_unknown")
    total = format_rupiah(tolls.get("total", 0))
    return total if complete else tr("toll_at_least", total=total)


def toll_rows(tolls):
    """``(section, gates, price)`` as text for each toll section."""
    return [
        (item.get("section") or "", _gates(item), format_rupiah(item.get("price", 0)))
        for item in tolls.get("items") or []
    ]


def toll_warning(tolls):
    """Text about the sections without a price, or an empty string."""
    if tolls.get("complete", True):
        return ""
    # The same section can be missing at more than one gate.
    names = dict.fromkeys(
        item.get("section") or _gates(item) for item in tolls.get("unpriced") or []
    )
    return tr("toll_partial", names=", ".join(filter(None, names)) or "?")


def toll_source_note(tolls):
    """Text when a price does not come from the official table yet."""
    press = any(item.get("source") == "press" for item in tolls.get("items") or [])
    return tr("toll_press") if press else ""


def toll_rows_html(tolls):
    """The toll sections as an HTML table, for the panel and the export."""
    rows = []
    for name, gates, price in toll_rows(tolls):
        text = "<br>".join(escape(part) for part in (name, gates) if part)
        rows.append(f'<tr><td>{text}</td><td align="right">{escape(price)}</td></tr>')
    return f'<table width="100%" cellpadding="3">{"".join(rows)}</table>' if rows else ""


def build_toll_layer(tolls):
    """Table layer with one row per toll section. A section without a price
    has an empty ``price_idr``. Returns None when the route has no toll road."""
    rows = [*(tolls.get("items") or []), *(tolls.get("unpriced") or [])]
    if not rows:
        return None
    from qgis.core import QgsFeature, QgsVectorLayer

    from .route_renderer import add_to_group

    keys = ("section", "from", "to", "price", "decree", "effective_from", "source")
    layer = QgsVectorLayer(
        "NoGeometry?field=section:string&field=from:string&field=to:string"
        "&field=price_idr:integer&field=decree:string"
        "&field=effective_from:string&field=source:string&field=class:integer",
        TOLL_LAYER_NAME, "memory",
    )
    for row in rows:
        feature = QgsFeature()
        feature.setAttributes([*(row.get(key) for key in keys), tolls.get("class")])
        layer.dataProvider().addFeature(feature)
    add_to_group(layer)
    return layer
