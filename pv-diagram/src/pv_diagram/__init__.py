"""pv-diagram: diagram nodes, animated connectors, and layouts for paintvid."""

from pv_diagram.builders import (
    build_architecture,
    build_class,
    build_component,
    build_dataflow,
    build_sequence,
)
from pv_diagram.connectors import Arrow, point_at_fraction, polyline_arc_lengths, slice_polyline
from pv_diagram.layouts import column, grid, row, tree
from pv_diagram.nodes import (
    ActorNode,
    ClassNode,
    DbNode,
    DiagramNode,
    ModuleNode,
    ServiceNode,
)

__version__ = "0.1.0"

__all__ = [
    "ActorNode",
    "Arrow",
    "ClassNode",
    "DbNode",
    "DiagramNode",
    "ModuleNode",
    "ServiceNode",
    "__version__",
    "build_architecture",
    "build_class",
    "build_component",
    "build_dataflow",
    "build_sequence",
    "column",
    "grid",
    "point_at_fraction",
    "polyline_arc_lengths",
    "row",
    "slice_polyline",
    "tree",
]
