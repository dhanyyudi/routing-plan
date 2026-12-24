"""Map layers for a fleet plan: one line per vehicle, and all stops."""

from .fleet import TIME_FORMAT
from .route_renderer import (
    LEG_COLORS, ROUTE_OPACITY, ROUTE_WIDTH, STOP_MID_RADIUS, STOP_START_END_RADIUS,
    STOP_STROKE_COLOR, STOP_STROKE_WIDTH, add_to_group,
)

ROUTES_LAYER_NAME = "Fleet routes"
STOPS_LAYER_NAME = "Fleet stops"
DEPOT_COLOR = "#1C1C1E"
UNASSIGNED_COLOR = "#8C8993"


def vehicle_color(index):
    return LEG_COLORS[index % len(LEG_COLORS)]


def build_fleet_routes(plan, vehicles):
    from qgis.core import (
        QgsCategorizedSymbolRenderer, QgsFeature, QgsGeometry, QgsLineSymbol,
        QgsPointXY, QgsRendererCategory, QgsVectorLayer,
    )

    layer = QgsVectorLayer(
        "MultiLineString?crs=EPSG:4326"
        "&field=vehicle:integer&field=profile:string&field=plate:string"
        "&field=stops:integer&field=distance_km:double&field=driving_min:double"
        "&field=end_time:string&field=toll_class:integer&field=toll_idr:integer"
        "&field=toll_complete:boolean",
        ROUTES_LAYER_NAME, "memory",
    )
    categories = []
    for route in plan.routes:
        number, vehicle, tolls = route.vehicle + 1, vehicles[route.vehicle], route.tolls or {}
        feature = QgsFeature()
        lines = [[QgsPointXY(lon, lat) for lat, lon in line] for line in route.lines if line]
        # The server can plan a route and still fail to draw its road line.
        if lines:
            feature.setGeometry(QgsGeometry.fromMultiPolylineXY(lines))
        feature.setAttributes([
            number, vehicle.profile, vehicle.plate, len(route.visits),
            round(route.distance_m / 1000, 3), round(route.driving_s / 60, 1),
            route.end.strftime(TIME_FORMAT),
            tolls.get("class"), tolls.get("total"), tolls.get("complete"),
        ])
        layer.dataProvider().addFeature(feature)
        symbol = QgsLineSymbol.createSimple({
            "color": vehicle_color(route.vehicle), "line_width": str(ROUTE_WIDTH),
            "capstyle": "round", "joinstyle": "round",
        })
        symbol.setOpacity(ROUTE_OPACITY)
        categories.append(QgsRendererCategory(number, symbol, f"Vehicle {number}"))
    layer.updateExtents()
    layer.setRenderer(QgsCategorizedSymbolRenderer("vehicle", categories))
    add_to_group(layer)
    return layer


def build_fleet_stops(plan, depot, stops):
    """``status`` is depot, visited, no_vehicle or unreachable. The label is
    the order in which the vehicle visits the stop."""
    from qgis.core import (
        QgsCategorizedSymbolRenderer, QgsFeature, QgsGeometry, QgsMarkerSymbol,
        QgsPointXY, QgsRendererCategory, QgsVectorLayer,
    )

    layer = QgsVectorLayer(
        "Point?crs=EPSG:4326"
        "&field=vehicle:integer&field=order:integer&field=name:string"
        "&field=arrival:string&field=status:string",
        STOPS_LAYER_NAME, "memory",
    )
    rows = [(depot, None, None, depot.name or "Depot", None, "depot")]
    for route in plan.routes:
        for visit in route.visits:
            stop = stops[visit.stop]
            rows.append((
                stop, route.vehicle + 1, visit.order, stop.name or f"Stop {visit.stop + 1}",
                visit.arrival.strftime(TIME_FORMAT), "visited",
            ))
    for index, unreachable in plan.unassigned:
        stop = stops[index]
        rows.append((
            stop, None, None, stop.name or f"Stop {index + 1}", None,
            "unreachable" if unreachable else "no_vehicle",
        ))
    for point, *attributes in rows:
        feature = QgsFeature()
        feature.setGeometry(QgsGeometry.fromPointXY(QgsPointXY(point.lon, point.lat)))
        feature.setAttributes(attributes)
        layer.dataProvider().addFeature(feature)
    layer.updateExtents()

    def category(value, color, shape, size, text):
        symbol = QgsMarkerSymbol.createSimple({
            "name": shape, "color": color, "size": str(size),
            "outline_color": STOP_STROKE_COLOR, "outline_width": str(STOP_STROKE_WIDTH),
        })
        return QgsRendererCategory(value, symbol, text)

    categories = [category("depot", DEPOT_COLOR, "square", STOP_START_END_RADIUS, "Depot")]
    for route in plan.routes:
        number = route.vehicle + 1
        categories.append(category(
            str(number), vehicle_color(route.vehicle), "circle", STOP_MID_RADIUS, f"Vehicle {number}",
        ))
    if plan.unassigned:
        for value, text in (("no_vehicle", "No vehicle"), ("unreachable", "No road")):
            categories.append(category(value, UNASSIGNED_COLOR, "diamond", STOP_MID_RADIUS, text))
    layer.setRenderer(QgsCategorizedSymbolRenderer(
        'coalesce(to_string("vehicle"), "status")', categories,
    ))
    _label_order(layer)
    add_to_group(layer, position=0)
    return layer


def _label_order(layer):
    from qgis.core import (
        QgsPalLayerSettings, QgsTextFormat, QgsVectorLayerSimpleLabeling,
    )
    from qgis.PyQt.QtGui import QColor, QFont

    font = QFont("Sans Serif", 8)
    font.setBold(True)
    text = QgsTextFormat()
    text.setFont(font)
    text.setColor(QColor("#ffffff"))
    settings = QgsPalLayerSettings()
    settings.fieldName = "order"
    settings.placement = QgsPalLayerSettings.Placement.OverPoint
    settings.setFormat(text)
    layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
    layer.setLabelsEnabled(True)
