"""Unit tests for pv-anim."""

import pytest
from pv_anim import (
    Canvas,
    ease_in,
    ease_in_cubic,
    ease_in_out,
    ease_out,
    ease_out_cubic,
    get_easing,
    hold,
    interpolate,
    linear,
)
from pv_core import Circle, Rect


def test_easing_curves() -> None:
    for fn in (linear, ease_in, ease_out, ease_in_out, ease_in_cubic, ease_out_cubic):
        assert fn(0.0) == pytest.approx(0.0)
        assert fn(1.0) == pytest.approx(1.0)
    assert ease_in(0.5) < 0.5
    assert ease_out(0.5) > 0.5
    assert ease_in_out(0.5) == pytest.approx(0.5)
    assert ease_in_cubic(0.5) == pytest.approx(0.125)
    assert ease_out_cubic(0.5) == pytest.approx(0.875)
    assert hold(0.0) == 0.0
    assert hold(0.99) == 0.0
    assert hold(1.0) == 1.0
    assert get_easing("linear") is linear
    with pytest.raises(ValueError):
        get_easing("unknown_curve")


def test_interpolation() -> None:
    assert interpolate(10, 20, 0.5) == pytest.approx(15.0)
    assert interpolate((0, 0), (10, 20), 0.25) == (2.5, 5.0)
    assert interpolate([0, 10], [10, 20], 0.5) == [5.0, 15.0]
    assert interpolate("#000000", "#ffffff", 0.5) == (128, 128, 128, 255)
    assert interpolate(True, False, 0.5) is True
    assert interpolate(True, False, 1.0) is False
    assert interpolate("foo", "bar", 0.5) == "foo"
    assert interpolate("foo", "bar", 1.0) == "bar"


def test_shape_keyframes_visibility_and_resolve() -> None:
    circle = Circle(100, 100, 30, fill="#00ffff")
    circle.animate("cx", [(0.0, 100), (2.0, 300)], ease="linear")
    circle.animate("fill", [(0.0, "#00ffff"), (2.0, "#ffff00")], ease="linear")
    circle.show(0.5, 2.5)

    assert not circle.visible_at(0.4)
    assert circle.visible_at(0.5)
    assert circle.visible_at(2.5)
    assert not circle.visible_at(2.6)

    assert circle.value_at("cx", 1.0) == pytest.approx(200.0)
    props = circle.resolve(1.0)
    assert props["cx"] == pytest.approx(200.0)
    assert props["fill"] == (128, 255, 128, 255)


def test_canvas_render_frame_at_time() -> None:
    c = Canvas(400, 200, background="#000000", fps=30, duration=4.0)
    r = Rect(20, 60, 80, 80, fill="#ff0000")
    r.animate("x", [(0.0, 20), (2.0, 280)], ease="linear")
    r.animate("opacity", [(0.0, 0.0), (2.0, 1.0)], ease="linear")
    c.add(r)

    f0 = c.render_frame(0.0)
    f2 = c.render_frame(2.0)
    assert f0.getpixel((60, 100)) == (0, 0, 0, 255)
    assert f2.getpixel((320, 100)) == (255, 0, 0, 255)
    assert f2.getpixel((60, 100)) == (0, 0, 0, 255)


def test_scale_and_rotation_render() -> None:
    c = Canvas(200, 200, background="#000000", duration=2.0)
    r = Rect(70, 70, 60, 60, fill="#00ff00", scale=1.5, rotation=45.0)
    c.add(r)
    img = c.render_frame(0.0)
    assert img.getpixel((100, 100)) == (0, 255, 0, 255)
