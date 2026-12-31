"""Map layers for addresses and places."""

from .geocoding import ATTRIBUTION, CONFIDENCES
from .route_renderer import STOP_MID_RADIUS, STOP_STROKE_COLOR, STOP_STROKE_WIDTH, add_to_group

NEARBY_LAYER_NAME = "Nearby places"
ADDRESS_LAYER_NAME = "Geocoded addresses"

CONFIDENCE_COLORS = {"high": "#188038", "medium": "#f29900", "low": "#d93025"}
# Another shape for each level, for people who do not see the difference in color.
CONFIDENCE_SHAPES = {"high": "circle", "medium": "square", "low": "triangle"}
NEARBY_COLOR = "#1a73e8"

# Columns that a table of addresses gets, after its own columns.
RESULT_FIELDS = (
    "geo_address", "geo_label", "geo_match", "geo_confidence", "geo_source", "geo_status",
)


def build_nearby_layer(places):
    from qgis.core import QgsFeature, QgsSingleSymbolRenderer, QgsVectorLayer

    layer = QgsVectorLayer(
        "Point?crs=EPSG:4326"
        "&field=rank:integer&field=name:string&field=label:string"
        "&field=distance_m:integer&field=source:string",
        NEARBY_LAYER_NAME, "memory",
    )
    for rank, place in enumerate(places, 1):
        feature = QgsFeature()
        feature.setGeometry(_point(place))
        feature.setAttributes([
            rank, place.short_name(), place.label, place.distance_m, place.source,
        ])
        layer.dataProvider().addFeature(feature)
    layer.updateExtents()
    layer.setRenderer(QgsSingleSymbolRenderer(_symbol(NEARBY_COLOR, "circle")))
    _credit(layer)
    add_to_group(layer, position=0)
    return layer


def kept_fields(names):
    """Indexes of the columns to copy. An older result in the same table gives
    way to the new one."""
    return [index for index, name in enumerate(names) if name.lower() not in RESULT_FIELDS]


def build_address_layer(fields, rows, name=ADDRESS_LAYER_NAME):
    """``rows`` has ``(attributes, address, place or None, status)`` for each
    row of the table. A row without a place stays in the table, without a point.

    A new route removes the "Routing Plan" group. This layer is not in it,
    because it uses quota and the user can correct its points by hand.
    """
    from qgis.core import (
        Qgis, QgsCategorizedSymbolRenderer, QgsCoordinateReferenceSystem, QgsFeature, QgsField,
        QgsFields, QgsMemoryProviderUtils, QgsProject, QgsRendererCategory,
    )
    from qgis.PyQt.QtCore import QMetaType

    keep = kept_fields([field.name() for field in fields])
    columns = QgsFields()
    for index in keep:
        columns.append(QgsField(fields[index]))
    for column in RESULT_FIELDS:
        columns.append(QgsField(column, QMetaType.Type.QString))
    layer = QgsMemoryProviderUtils.createMemoryLayer(
        name, columns, Qgis.WkbType.Point, QgsCoordinateReferenceSystem("EPSG:4326"),
    )
    features = []
    for attributes, address, place, status in rows:
        feature = QgsFeature(layer.fields())
        found = ("", "", "", "")
        if place is not None:
            feature.setGeometry(_point(place))
            found = (place.label, place.match, place.confidence, place.source)
        feature.setAttributes([*(attributes[index] for index in keep), address, *found, status])
        features.append(feature)
    layer.dataProvider().addFeatures(features)
    layer.updateExtents()
    layer.setRenderer(QgsCategorizedSymbolRenderer("geo_confidence", [
        QgsRendererCategory(
            level, _symbol(CONFIDENCE_COLORS[level], CONFIDENCE_SHAPES[level]), level.capitalize(),
        )
        for level in CONFIDENCES
    ]))
    _credit(layer)
    project = QgsProject.instance()
    project.addMapLayer(layer, False)
    project.layerTreeRoot().insertLayer(0, layer)
    return layer


def _point(place):
    from qgis.core import QgsGeometry, QgsPointXY

    return QgsGeometry.fromPointXY(QgsPointXY(place.lon, place.lat))


def _symbol(color, shape):
    from qgis.core import QgsMarkerSymbol

    return QgsMarkerSymbol.createSimple({
        "name": shape, "color": color, "size": str(STOP_MID_RADIUS / 2),
        "outline_color": STOP_STROKE_COLOR, "outline_width": str(STOP_STROKE_WIDTH / 3),
    })


def _credit(layer):
    """The licences ask for the data credits. They stay with the layer."""
    metadata = layer.metadata()
    metadata.setRights(list(ATTRIBUTION))
    layer.setMetadata(metadata)
