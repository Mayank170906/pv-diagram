"""pv-core: static canvas, shapes, paths, and color parsing for paintvid."""

from pv_core.canvas import Canvas
from pv_core.color import parse_color
from pv_core.path import Path
from pv_core.shapes import Circle, Ellipse, Image, Line, PathShape, Polygon, Rect, Shape, Text

__version__ = "0.1.0"

__all__ = [
    "Canvas",
    "Circle",
    "Ellipse",
    "Image",
    "Line",
    "Path",
    "PathShape",
    "Polygon",
    "Rect",
    "Shape",
    "Text",
    "__version__",
    "parse_color",
]
