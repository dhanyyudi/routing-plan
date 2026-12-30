"""A marker on the map that the user can drag."""

from qgis.PyQt.QtCore import Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor
from qgis.core import (
    Qgis, QgsCoordinateReferenceSystem, QgsCoordinateTransform, QgsPointXY, QgsProject,
    QgsRectangle,
)
from qgis.gui import QgsMapToolPan, QgsVertexMarker

MARKER_COLOR = "#d93025"
MARKER_SIZE = 18
# Distance in pixels from the centre of the marker where a drag still takes it.
GRAB_RADIUS = 16


def wgs84_transform(canvas):
    """From the map to longitude and latitude."""
    return QgsCoordinateTransform(
        canvas.mapSettings().destinationCrs(),
        QgsCoordinateReferenceSystem("EPSG:4326"), QgsProject.instance(),
    )


def map_centre(canvas, widest_degrees=2):
    """``(lat, lon)`` of the middle of the map, or None when the map shows such
    a large area that its middle says nothing about where the user looks."""
    try:
        extent = wgs84_transform(canvas).transformBoundingBox(canvas.extent())
    except Exception:
        # The map can show an area that has no longitude and latitude.
        return None
    if extent.isEmpty() or not extent.isFinite() or extent.width() > widest_degrees:
        return None
    return round(extent.center().y(), 6), round(extent.center().x(), 6)


class MarkerTool(QgsMapToolPan):
    """The normal pan tool, but a drag on the marker moves the marker."""

    # Latitude and longitude, when the user drops the marker.
    moved = pyqtSignal(float, float)

    def __init__(self, canvas):
        super().__init__(canvas)
        self._marker = QgsVertexMarker(canvas)
        self._marker.setIconType(QgsVertexMarker.IconType.ICON_CIRCLE)
        self._marker.setIconSize(MARKER_SIZE)
        self._marker.setPenWidth(4)
        self._marker.setColor(QColor(MARKER_COLOR))
        self._marker.setFillColor(QColor(255, 255, 255, 160))
        self._marker.hide()
        self._dragging = False

    def show_at(self, lat, lon, scale):
        """Put the marker at a point and show the map around it. ``scale`` is,
        for example, 10000 for 1:10,000."""
        canvas = self.canvas()
        to_map = wgs84_transform(canvas)
        self._marker.setCenter(
            to_map.transform(QgsPointXY(lon, lat), Qgis.TransformDirection.Reverse)
        )
        self._marker.show()
        # The map of a project without layers can have no extent, and then it
        # cannot change its scale. So give it one first.
        around = QgsRectangle.fromCenterAndSize(QgsPointXY(lon, lat), 0.02, 0.02)
        canvas.setExtent(to_map.transformBoundingBox(around, Qgis.TransformDirection.Reverse))
        canvas.zoomScale(scale)
        canvas.refresh()

    def remove(self):
        """Take the marker off the map. The tool cannot be used after this."""
        self.canvas().scene().removeItem(self._marker)

    def _is_on_marker(self, event):
        if not self._marker.isVisible():
            return False
        offset = event.pos() - self.toCanvasCoordinates(self._marker.center())
        return offset.manhattanLength() <= GRAB_RADIUS

    def canvasPressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and self._is_on_marker(event):
            self._dragging = True
            self.canvas().setCursor(Qt.CursorShape.ClosedHandCursor)
        else:
            super().canvasPressEvent(event)

    def canvasMoveEvent(self, event):
        if self._dragging:
            self._marker.setCenter(event.mapPoint())
            return
        if event.buttons() == Qt.MouseButton.NoButton:
            on_marker = self._is_on_marker(event)
            self.canvas().setCursor(
                Qt.CursorShape.SizeAllCursor if on_marker else Qt.CursorShape.OpenHandCursor
            )
        super().canvasMoveEvent(event)

    def canvasReleaseEvent(self, event):
        if not self._dragging:
            super().canvasReleaseEvent(event)
            return
        self._dragging = False
        self.canvas().setCursor(Qt.CursorShape.OpenHandCursor)
        self._marker.setCenter(event.mapPoint())
        point = wgs84_transform(self.canvas()).transform(event.mapPoint())
        self.moved.emit(point.y(), point.x())
