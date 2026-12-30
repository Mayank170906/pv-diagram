"""Unit tests for pv-render."""

from pathlib import Path

import imageio.v2 as imageio
import pv_render  # noqa: F401 - installs Canvas.render
import pytest
from pv_anim import Canvas
from pv_core import Rect


def _simple_canvas(duration: float = 1.0, fps: float = 30.0) -> Canvas:
    c = Canvas(160, 96, background="#0f172a", fps=fps, duration=duration)
    r = Rect(10, 28, 40, 40, fill="#38bdf8", radius=6)
    r.animate("x", [(0.0, 10), (duration, 110)], ease="linear")
    c.add(r)
    return c


def test_render_mp4_one_second_clip(tmp_path: Path) -> None:
    c = _simple_canvas(duration=1.0, fps=30.0)
    out = c.render(tmp_path / "clip.mp4", progress_every=0)
    assert out.exists() and out.stat().st_size > 0

    reader = imageio.get_reader(str(out))
    meta = reader.get_meta_data()
    count = reader.count_frames()
    reader.close()
    assert count == 30
    assert meta.get("duration", 0) == pytest.approx(1.0, abs=0.15)


def test_render_gif_clip(tmp_path: Path) -> None:
    c = _simple_canvas(duration=0.5, fps=10.0)
    out = c.render(tmp_path / "clip.gif", progress_every=0)
    assert out.exists() and out.stat().st_size > 0


def test_render_unsupported_extension(tmp_path: Path) -> None:
    c = _simple_canvas()
    with pytest.raises(ValueError):
        c.render(tmp_path / "clip.xyz")
