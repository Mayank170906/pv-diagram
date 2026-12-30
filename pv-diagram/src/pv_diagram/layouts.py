"""Deterministic diagram layouts (no force-directed simulation)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

from pv_diagram.nodes import DiagramNode


def row(
    items: Sequence[DiagramNode],
    *,
    x: float = 100.0,
    y: float = 300.0,
    gap: float = 120.0,
) -> list[DiagramNode]:
    """Place *items* left-to-right starting at ``(x, y)``."""
    cursor = float(x)
    for node in items:
        node.props["x"] = cursor
        node.props["y"] = float(y)
        cursor += float(node.props["w"]) + float(gap)
    return list(items)


def column(
    items: Sequence[DiagramNode],
    *,
    x: float = 540.0,
    y: float = 100.0,
    gap: float = 60.0,
) -> list[DiagramNode]:
    """Place *items* top-to-bottom starting at ``(x, y)``."""
    cursor = float(y)
    for node in items:
        node.props["x"] = float(x)
        node.props["y"] = cursor
        cursor += float(node.props["h"]) + float(gap)
    return list(items)


def grid(
    items: Sequence[DiagramNode],
    *,
    rows: int | None = None,
    cols: int | None = None,
    x: float = 100.0,
    y: float = 120.0,
    gap_x: float = 80.0,
    gap_y: float = 70.0,
) -> list[DiagramNode]:
    """Place *items* in a deterministic grid."""
    count = len(items)
    if count == 0:
        return []
    if cols is None and rows is None:
        cols = math.ceil(math.sqrt(count))
    elif cols is None and rows is not None:
        cols = math.ceil(count / max(1, rows))
    eff_cols = max(1, int(cols or 1))
    cell_w = max(float(n.props["w"]) for n in items)
    cell_h = max(float(n.props["h"]) for n in items)
    for idx, node in enumerate(items):
        r, c = divmod(idx, eff_cols)
        node.props["x"] = float(x) + c * (cell_w + float(gap_x))
        node.props["y"] = float(y) + r * (cell_h + float(gap_y))
    return list(items)


def tree(
    root: DiagramNode,
    children_map: Mapping[DiagramNode, Sequence[DiagramNode]],
    *,
    x: float = 640.0,
    y: float = 90.0,
    gap_x: float = 50.0,
    gap_y: float = 120.0,
) -> list[DiagramNode]:
    """Lay out a tree top-down centered around horizontal position *x*."""
    visited: list[DiagramNode] = []

    def _subtree_width(node: DiagramNode) -> float:
        kids = list(children_map.get(node, ()))
        if not kids:
            return float(node.props["w"])
        total = sum(_subtree_width(k) for k in kids) + gap_x * (len(kids) - 1)
        return max(float(node.props["w"]), total)

    def _place(node: DiagramNode, center_x: float, top_y: float) -> None:
        node.props["x"] = center_x - float(node.props["w"]) / 2.0
        node.props["y"] = top_y
        visited.append(node)
        kids = list(children_map.get(node, ()))
        if not kids:
            return
        widths = [_subtree_width(k) for k in kids]
        total_w = sum(widths) + gap_x * (len(kids) - 1)
        cursor = center_x - total_w / 2.0
        next_y = top_y + float(node.props["h"]) + gap_y
        for kid, kw in zip(kids, widths, strict=True):
            _place(kid, cursor + kw / 2.0, next_y)
            cursor += kw + gap_x

    _place(root, float(x), float(y))
    return visited
