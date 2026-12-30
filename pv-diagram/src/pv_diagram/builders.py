"""High-level builders for common software-engineering diagrams."""

from __future__ import annotations

from typing import Any

from pv_anim import Canvas
from pv_core import Line, Text

from pv_diagram.connectors import Arrow
from pv_diagram.layouts import grid, row
from pv_diagram.nodes import ActorNode, ClassNode, DbNode, DiagramNode, ModuleNode, ServiceNode

NODE_TYPES: dict[str, type[DiagramNode]] = {
    "module": ModuleNode,
    "class": ClassNode,
    "service": ServiceNode,
    "db": DbNode,
    "actor": ActorNode,
}


def _make_node(item: dict[str, Any], default_kind: str = "module") -> tuple[str, DiagramNode]:
    node_id = str(item.get("id") or item["label"])
    kind = str(item.get("type", default_kind)).lower()
    cls = NODE_TYPES.get(kind, ModuleNode)
    kwargs: dict[str, Any] = {}
    for key in ("x", "y", "w", "h", "subtitle", "fill", "stroke", "accent"):
        if key in item:
            kwargs[key] = item[key]
    node = cls(str(item["label"]), **kwargs)
    return node_id, node


def _build_generic(
    spec: dict[str, Any],
    *,
    default_kind: str,
    layout_mode: str = "row",
    canvas: Canvas | None = None,
) -> tuple[Canvas, dict[str, DiagramNode], list[Arrow]]:
    c = canvas or Canvas(
        int(spec.get("width", 1280)),
        int(spec.get("height", 720)),
        background=spec.get("background", "#0f172a"),
        fps=float(spec.get("fps", 30.0)),
        duration=float(spec.get("duration", 5.0)),
    )
    if spec.get("title"):
        c.add(
            Text(str(spec["title"]), c.width / 2.0, 52, size=34, color="#f8fafc", anchor="ma"),
            z=10,
        )

    nodes: dict[str, DiagramNode] = {}
    needs_layout: list[DiagramNode] = []
    for raw in spec.get("nodes", []):
        nid, node = _make_node(raw, default_kind=default_kind)
        nodes[nid] = node
        if "x" not in raw or "y" not in raw:
            needs_layout.append(node)

    if needs_layout:
        if layout_mode == "grid":
            grid(needs_layout, x=140, y=160, gap_x=110, gap_y=90)
        else:
            total_w = sum(float(n.props["w"]) for n in needs_layout)
            gap = max(60.0, min(140.0, (c.width - 200.0 - total_w) / max(1, len(needs_layout) - 1)))
            used = total_w + gap * max(0, len(needs_layout) - 1)
            row(needs_layout, x=(c.width - used) / 2.0, y=c.height / 2.0 - 44.0, gap=gap)

    for node in nodes.values():
        c.add(node)

    arrows: list[Arrow] = []
    for edge in spec.get("edges", []):
        src = nodes[str(edge["from"])]
        dst = nodes[str(edge["to"])]
        arr = Arrow(
            src,
            str(edge.get("from_anchor", "E")),
            dst,
            str(edge.get("to_anchor", "W")),
            label=edge.get("label"),
            style=str(edge.get("style", "solid")),
            route=str(edge.get("route", "straight")),
            stroke=edge.get("stroke", "#38bdf8"),
        )
        if "grow" in edge:
            s, e = edge["grow"]
            arr.grow(float(s), float(e))
        if "packet" in edge:
            ps, pe = edge["packet"]
            arr.packet(float(ps), float(pe))
        c.add(arr)
        arrows.append(arr)

    return c, nodes, arrows


def build_architecture(
    spec: dict[str, Any],
    canvas: Canvas | None = None,
) -> tuple[Canvas, dict[str, DiagramNode], list[Arrow]]:
    return _build_generic(spec, default_kind="module", layout_mode="row", canvas=canvas)


def build_component(
    spec: dict[str, Any],
    canvas: Canvas | None = None,
) -> tuple[Canvas, dict[str, DiagramNode], list[Arrow]]:
    return _build_generic(spec, default_kind="service", layout_mode="grid", canvas=canvas)


def build_dataflow(
    spec: dict[str, Any],
    canvas: Canvas | None = None,
) -> tuple[Canvas, dict[str, DiagramNode], list[Arrow]]:
    return _build_generic(spec, default_kind="module", layout_mode="row", canvas=canvas)


def build_class(
    spec: dict[str, Any],
    canvas: Canvas | None = None,
) -> tuple[Canvas, dict[str, DiagramNode], list[Arrow]]:
    return _build_generic(spec, default_kind="class", layout_mode="grid", canvas=canvas)


def build_sequence(
    spec: dict[str, Any],
    canvas: Canvas | None = None,
) -> tuple[Canvas, dict[str, DiagramNode], list[Arrow]]:
    """Build a sequence diagram with vertical lifelines and horizontal messages."""
    c = canvas or Canvas(
        int(spec.get("width", 1280)),
        int(spec.get("height", 720)),
        background=spec.get("background", "#0f172a"),
        fps=float(spec.get("fps", 30.0)),
        duration=float(spec.get("duration", 5.0)),
    )
    if spec.get("title"):
        c.add(
            Text(str(spec["title"]), c.width / 2.0, 44, size=32, color="#f8fafc", anchor="ma"),
            z=10,
        )

    actors_spec = spec.get("actors", [])
    nodes: dict[str, DiagramNode] = {}
    ordered: list[DiagramNode] = []
    for raw in actors_spec:
        nid, node = _make_node(raw, default_kind="service")
        node.props["w"] = float(raw.get("w", 170))
        node.props["h"] = float(raw.get("h", 60))
        nodes[nid] = node
        ordered.append(node)

    if ordered:
        gap = max(60.0, (c.width - 200.0 - len(ordered) * 170.0) / max(1, len(ordered) - 1))
        total_w = len(ordered) * 170.0 + gap * max(0, len(ordered) - 1)
        row(ordered, x=(c.width - total_w) / 2.0, y=110.0, gap=gap)
        for node in ordered:
            cx, sy = node.anchor("S")
            c.add(Line(cx, sy, cx, c.height - 60, stroke="#334155", stroke_width=2), z=0)
            c.add(node, z=2)

    arrows: list[Arrow] = []
    messages = spec.get("messages", [])
    step_y = 210.0
    gap_y = min(90.0, (c.height - 290.0) / max(1, len(messages)))
    for i, msg in enumerate(messages):
        src = nodes[str(msg["from"])]
        dst = nodes[str(msg["to"])]
        y = step_y + i * gap_y
        sx, _ = src.anchor("center")
        dx, _ = dst.anchor("center")
        # Create invisible anchor pins on the lifelines at height y.
        pin_a = ModuleNode("", x=sx, y=y, w=0, h=0, opacity=0.0)
        pin_b = ModuleNode("", x=dx, y=y, w=0, h=0, opacity=0.0)
        arr = Arrow(
            pin_a,
            "center",
            pin_b,
            "center",
            label=msg.get("label"),
            style=str(msg.get("style", "solid")),
            stroke=msg.get("stroke", "#38bdf8"),
        )
        if "grow" in msg:
            s, e = msg["grow"]
            arr.grow(float(s), float(e))
        c.add(arr, z=3)
        arrows.append(arr)

    return c, nodes, arrows
