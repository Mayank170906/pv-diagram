"""Unit tests for pv-dsl."""

from pathlib import Path

import pytest
from pv_dsl import SceneValidationError, load_scene
from pv_dsl.__main__ import main as cli_main

ROOT = Path(__file__).resolve().parent.parent.parent
TEMPLATES = ROOT / "templates"


@pytest.mark.parametrize(
    "name",
    ["architecture.json", "sequence.json", "flipbook.json", "walkthrough.json"],
)
def test_templates_load_and_render_frame(name: str) -> None:
    canvas = load_scene(TEMPLATES / name)
    img = canvas.render_frame(0.5)
    assert img.size == (canvas.width, canvas.height)


def test_shapes_and_keyframes_round_trip() -> None:
    scene = {
        "canvas": {"width": 320, "height": 180, "background": "#000000", "fps": 10, "duration": 2.0},
        "shapes": [
            {
                "type": "rect",
                "x": 10,
                "y": 10,
                "w": 60,
                "h": 40,
                "fill": "#ff0000",
                "show": [0.0, 2.0],
                "animate": {
                    "x": {"keyframes": [[0.0, 10], [2.0, 210]], "ease": "linear"},
                },
            },
            {"type": "circle", "cx": 160, "cy": 90, "r": 20, "fill": "#00ff00"},
            {
                "type": "path",
                "commands": [["M", 10, 120], ["Q", 80, 160, 150, 120]],
                "stroke": "#38bdf8",
                "stroke_width": 3,
            },
        ],
    }
    canvas = load_scene(scene)
    f0 = canvas.render_frame(0.0)
    f2 = canvas.render_frame(2.0)
    assert f0.getpixel((40, 30)) == (255, 0, 0, 255)
    assert f2.getpixel((240, 30)) == (255, 0, 0, 255)


def test_malformed_inputs_raise_located_errors() -> None:
    with pytest.raises(SceneValidationError, match=r"scene\.shapes\[0\]"):
        load_scene({"shapes": [{"x": 10, "y": 10}]})

    with pytest.raises(SceneValidationError, match=r"scene\.shapes\[0\]"):
        load_scene({"shapes": [{"type": "nonexistent"}]})

    with pytest.raises(SceneValidationError, match=r"scene\.diagram\.type"):
        load_scene({"diagram": {"type": "invalid_diagram"}})

    with pytest.raises(SceneValidationError, match=r"scene\.story\[0\]\.focus"):
        load_scene(
            {
                "diagram": {"type": "architecture", "nodes": [{"id": "a", "label": "A"}]},
                "story": [{"action": "step", "focus": "missing_id"}],
            }
        )


def test_cli_renders_gif(tmp_path: Path) -> None:
    out = tmp_path / "arch.gif"
    rc = cli_main([str(TEMPLATES / "flipbook.json"), str(out), "--end", "0.5"])
    assert rc == 0
    assert out.exists() and out.stat().st_size > 0
