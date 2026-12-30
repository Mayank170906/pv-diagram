"""Unit tests for pv-diagram."""

import pytest
from pv_anim import Canvas
from pv_diagram import (
    ActorNode,
    Arrow,
    ClassNode,
    DbNode,
    ModuleNode,
    ServiceNode,
    build_architecture,
    build_class,
    build_component,
    build_dataflow,
    build_sequence,
    column,
    grid,
    point_at_fraction,
    polyline_arc_lengths,
    row,
    slice_polyline,
    tree,
)


def test_node_anchors_and_moved_endpoints() -> None:
    a = ModuleNode("A", x=100, y=200, w=200, h=100)
    b = ServiceNode("B", x=500, y=200, w=200, h=100)
    assert a.anchor("center") == (200.0, 250.0)
    assert a.anchor("N") == (200.0, 200.0)
    assert a.anchor("S") == (200.0, 300.0)
    assert a.anchor("E") == (300.0, 250.0)
    assert a.anchor("W") == (100.0, 250.0)
    assert a.anchor("NE") == (300.0, 200.0)
    assert a.anchor("NW") == (100.0, 200.0)
    assert a.anchor("SE") == (300.0, 300.0)
    assert a.anchor("SW") == (100.0, 300.0)

    b.animate("x", [(0.0, 500.0), (2.0, 700.0)], ease="linear")
    arr = Arrow(a, "E", b, "W")
    assert arr.full_points(0.0)[-1] == pytest.approx((500.0, 250.0))
    assert arr.full_points(2.0)[-1] == pytest.approx((700.0, 250.0))


def test_arc_length_partial_reveal_and_packet() -> None:
    pts = [(0.0, 0.0), (100.0, 0.0), (100.0, 100.0)]
    cum = polyline_arc_lengths(pts)
    assert cum == pytest.approx([0.0, 100.0, 200.0])
    assert slice_polyline(pts, 0.0) == []
    assert slice_polyline(pts, 0.5) == [(0.0, 0.0), (100.0, 0.0)]
    assert point_at_fraction(pts, 0.75) == pytest.approx((100.0, 50.0))

    a = ModuleNode("A", x=0, y=0, w=100, h=100)
    b = ModuleNode("B", x=300, y=0, w=100, h=100)
    arr = Arrow(a, "E", b, "W").grow(1.0, 3.0, ease="linear").packet(2.0, 4.0, ease="linear")
    assert arr.reveal_fraction(0.5) == 0.0
    assert arr.reveal_fraction(2.0) == pytest.approx(0.5)
    assert arr.reveal_fraction(3.5) == 1.0
    assert arr.packet_position(1.5) is None
    assert arr.packet_position(3.0) == pytest.approx((200.0, 50.0))


def test_deterministic_layouts() -> None:
    n1, n2, n3 = ModuleNode("1", w=100, h=50), ModuleNode("2", w=100, h=50), ModuleNode("3", w=100, h=50)
    row([n1, n2, n3], x=10, y=20, gap=50)
    assert n1.props["x"] == 10 and n2.props["x"] == 160 and n3.props["x"] == 310

    column([n1, n2], x=50, y=10, gap=40)
    assert n1.props["y"] == 10 and n2.props["y"] == 100

    grid([n1, n2, n3], cols=2, x=0, y=0, gap_x=20, gap_y=30)
    assert (n1.props["x"], n1.props["y"]) == (0, 0)
    assert (n2.props["x"], n2.props["y"]) == (120, 0)
    assert (n3.props["x"], n3.props["y"]) == (0, 80)

    placed = tree(n1, {n1: [n2, n3]}, x=500, y=20)
    assert len(placed) == 3
    assert n2.props["x"] < n3.props["x"]


def test_builders_and_all_node_types_render() -> None:
    c = Canvas(800, 400, background="#0f172a", duration=2.0)
    for idx, cls in enumerate((ModuleNode, ClassNode, ServiceNode, DbNode, ActorNode)):
        c.add(cls(cls.__name__, x=20 + idx * 150, y=120, w=130, h=90, subtitle="sub"))
    img = c.render_frame(0.0)
    assert img.size == (800, 400)

    arch_spec = {
        "title": "Arch",
        "nodes": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
        "edges": [{"from": "a", "to": "b", "grow": [0, 1]}],
    }
    ac, an, aa = build_architecture(arch_spec)
    assert len(an) == 2 and len(aa) == 1 and ac.render_frame(0.5).size == (1280, 720)

    cc, cn, _ = build_component({"nodes": [{"id": "x", "label": "X"}]})
    dc, dn, _ = build_dataflow({"nodes": [{"id": "x", "label": "X"}]})
    clc, cln, _ = build_class({"nodes": [{"id": "x", "label": "X"}]})
    assert len(cn) == len(dn) == len(cln) == 1
    assert cc.width == dc.width == clc.width == 1280

    sc, sn, sa = build_sequence(
        {
            "title": "Seq",
            "actors": [{"id": "u", "label": "User"}, {"id": "api", "label": "API"}],
            "messages": [{"from": "u", "to": "api", "label": "GET /items", "grow": [0, 1]}],
        }
    )
    assert len(sn) == 2 and len(sa) == 1 and sc.render_frame(1.0).size == (1280, 720)
