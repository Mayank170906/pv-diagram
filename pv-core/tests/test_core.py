"""Unit tests for pv-core."""

from pathlib import Path as FilePath

import pytest
from PIL import Image as PILImage
from pv_core import (
    Canvas,
    Circle,
    Ellipse,
    Image,
    Line,
    Path,
    PathShape,
    Polygon,
    Rect,
    Text,
    parse_color,
)


def test_parse_color_variants() -> None:
    assert parse_color(None) is None
    assert parse_color("#fff") == (255, 255, 255, 255)
    assert parse_color("#f0a8") == (255, 0, 170, 136)
    assert parse_color("#38bdf8") == (56, 189, 248, 255)
    assert parse_color("#38bdf880") == (56, 189, 248, 128)
    assert parse_color("rgb(10, 20, 30)") == (10, 20, 30, 255)
    assert parse_color("rgba(10, 20, 30, 0.5)") == (10, 20, 30, 128)
    assert parse_color("rgba(10, 20, 30, 128)") == (10, 20, 30, 128)
    assert parse_color("red") == (255, 0, 0, 255)
    assert parse_color("transparent") == (0, 0, 0, 0)
    assert parse_color((1, 2, 3)) == (1, 2, 3, 255)
    assert parse_color((1, 2, 3, 0.5)) == (1, 2, 3, 128)

    with pytest.raises(ValueError):
        parse_color("#12345")
    with pytest.raises(ValueError):
        parse_color("not-a-color")


def test_path_sampling() -> None:
    p = (
        Path()
        .move_to(0, 0)
        .line_to(100, 0)
        .quad_to(150, 50, 100, 100)
        .cubic_to(60, 120, 40, 120, 0, 100)
        .close()
    )
    pts = p.sample(steps=10)
    assert p.is_closed is True
    assert pts[0] == (0.0, 0.0)
    assert pts[-1] == (0.0, 0.0)
    assert len(pts) == 2 + 10 + 10 + 1


def test_rect_circle_ellipse_polygon_line_render() -> None:
    c = Canvas(200, 200, background="#000000")
    c.add(Rect(10, 10, 40, 30, fill="#ff0000", radius=6, stroke="#ffffff", stroke_width=2))
    c.add(Circle(100, 50, 20, fill="#00ff00"))
    c.add(Ellipse(130, 20, 50, 30, fill="#0000ff"))
    c.add(Polygon([(20, 120), (80, 120), (50, 170)], fill="#ffff00"))
    c.add(Line(100, 150, 180, 180, stroke="#ffffff", stroke_width=4))
    img = c.render_frame()
    assert img.getpixel((25, 25)) == (255, 0, 0, 255)
    assert img.getpixel((100, 50)) == (0, 255, 0, 255)
    assert img.getpixel((155, 35)) == (0, 0, 255, 255)
    assert img.getpixel((50, 140)) == (255, 255, 0, 255)
    assert img.getpixel((140, 165))[0] > 200


def test_z_order() -> None:
    c = Canvas(100, 100, background="#000000")
    c.add(Rect(10, 10, 80, 80, fill="#ff0000"), z=5)
    c.add(Rect(10, 10, 80, 80, fill="#00ff00"), z=1)
    img = c.render_frame()
    assert img.getpixel((50, 50)) == (255, 0, 0, 255)


def test_text_measure_and_render() -> None:
    t = Text("Hello", 20, 20, size=24, color="white", bg="#1e293b", bg_padding=8, bg_radius=4)
    w, h = t.measure()
    assert w > 16 and h > 16

    c = Canvas(240, 100, background="#000000")
    c.add(t)
    img = c.render_frame()
    bx0, by0, bx1, by1 = t._measure_bbox(t.props)
    cx, cy = int((bx0 + bx1) / 2), int((by0 + by1) / 2)
    assert img.getpixel((cx, cy)) != (0, 0, 0, 255)


def test_image_scaling_and_cache(tmp_path: FilePath) -> None:
    src = tmp_path / "src.png"
    PILImage.new("RGBA", (40, 20), (12, 180, 240, 255)).save(src)
    im = Image(src, 10, 10, w=80, h=40)
    c = Canvas(120, 80, background="#000000")
    c.add(im)
    img = c.render_frame()
    assert img.getpixel((85, 45)) == (12, 180, 240, 255)
    assert (80, 40) in im._resize_cache


def test_path_shape_and_save_frame(tmp_path: FilePath) -> None:
    p = Path().move_to(20, 20).line_to(100, 20).quad_to(120, 80, 20, 80).close()
    c = Canvas(140, 100, background="#0f172a")
    c.add(PathShape(p, fill="#38bdf8", stroke="#ffffff", stroke_width=2))
    out = c.save_frame(tmp_path / "out.png")
    assert out.exists() and out.stat().st_size > 0
