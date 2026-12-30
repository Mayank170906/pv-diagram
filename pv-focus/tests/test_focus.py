"""Unit tests for pv-focus."""

import pytest
from pv_anim import Canvas
from pv_diagram import Arrow, ModuleNode, row
from pv_focus import Camera, Story, highlight


def test_camera_transform_math_and_follow() -> None:
    c = Canvas(640, 360, background="#0f172a", duration=4.0)
    a = ModuleNode("A", x=100, y=120, w=120, h=80)
    c.add(a)
    cam = Camera(c)
    cam.zoom_to(a, dur=1.0, start=0.0, zoom=2.0)
    cx, cy, z = cam.state_at(1.0)
    assert (cx, cy) == pytest.approx(a.anchor("center"))
    assert z == pytest.approx(2.0)

    cam.add_caption("Hello", 0.5, 2.0)
    frame = c.render_frame(1.0)
    assert frame.size == (640, 360)

    a.animate("x", [(0.0, 100.0), (2.0, 300.0)], ease="linear")
    cam.follow(a, start=0.0, end=2.0)
    fx, _, _ = cam.state_at(2.0)
    assert fx == pytest.approx(360.0)


def test_spotlight_dims_only_non_focused_shapes() -> None:
    c = Canvas(640, 360, duration=3.0)
    a = ModuleNode("A", x=40, y=120, w=120, h=80)
    b = ModuleNode("B", x=240, y=120, w=120, h=80)
    c.add(a)
    c.add(b)
    highlight(c, a, start=0.5, dur=1.5, dim_level=0.3, fade=0.2)
    assert a.value_at("opacity", 1.2) == pytest.approx(1.0)
    assert b.value_at("opacity", 1.2) == pytest.approx(0.3)
    assert b.value_at("opacity", 2.1) == pytest.approx(1.0)


def test_story_expansion_timeline_and_duration() -> None:
    c = Canvas(800, 400, duration=1.0)
    a = ModuleNode("A", w=160, h=80)
    b = ModuleNode("B", w=160, h=80)
    row([a, b], x=120, y=160, gap=180)
    c.add(a)
    c.add(b)
    arr = Arrow(a, "E", b, "W")
    c.add(arr)

    story = (
        Story(c)
        .step(focus=a, note="Step 1", dur=1.2)
        .link(arr, grow=1.0, packet=True)
        .zoom(None, dur=0.8)
        .caption("Done", dur=1.0)
    )
    total = story.build()
    assert total == pytest.approx(4.0)
    assert c.duration == pytest.approx(4.0)
    assert arr.reveal_fraction(1.2) == pytest.approx(0.0)
    assert arr.reveal_fraction(2.2) == pytest.approx(1.0)
