"""Unit tests for pv-frames."""

from pathlib import Path

from PIL import Image as PILImage
from pv_core import Canvas
from pv_frames import AnimatedSprite, SpriteShape


def _solid(rgb: tuple[int, int, int]) -> PILImage.Image:
    return PILImage.new("RGBA", (16, 16), (*rgb, 255))


def test_loop_vs_play_once() -> None:
    frames = [_solid((255, 0, 0)), _solid((0, 255, 0)), _solid((0, 0, 255))]

    looping = AnimatedSprite(frames, fps=2.0, loop=True)
    looping.update(0.5)
    assert looping.frame_index == 1
    looping.update(1.0)  # total 1.5s -> raw 3 -> wrap to 0
    assert looping.frame_index == 0
    assert looping.finished is False

    once = AnimatedSprite(frames, fps=2.0, loop=False)
    once.update(5.0)
    assert once.frame_index == 2
    assert once.finished is True


def test_from_sheet_order() -> None:
    sheet = PILImage.new("RGBA", (40, 20), (0, 0, 0, 255))
    colors = [
        (255, 0, 0, 255),
        (0, 255, 0, 255),
        (0, 0, 255, 255),
        (255, 255, 0, 255),
    ]
    idx = 0
    for r in range(2):
        for c in range(2):
            tile = PILImage.new("RGBA", (20, 10), colors[idx])
            sheet.paste(tile, (c * 20, r * 10))
            idx += 1

    sprite = AnimatedSprite.from_sheet(sheet, rows=2, cols=2, fps=4.0)
    assert len(sprite.frames) == 4
    for i, expected in enumerate(colors):
        assert sprite.frames[i].getpixel((5, 5)) == expected


def test_from_callback_and_images(tmp_path: Path) -> None:
    cb = AnimatedSprite.from_callback(lambda i: _solid((i * 50, 0, 0)), n=4, fps=4.0)
    assert len(cb.frames) == 4
    assert cb.frame_at(0.5).getpixel((0, 0)) == (100, 0, 0, 255)

    p0 = tmp_path / "f0.png"
    p1 = tmp_path / "f1.png"
    _solid((10, 20, 30)).save(p0)
    _solid((40, 50, 60)).save(p1)
    from_imgs = AnimatedSprite.from_images([p0, p1], fps=2.0)
    assert from_imgs.frame_at(0.5).getpixel((0, 0)) == (40, 50, 60, 255)


def test_named_clips_and_sprite_shape() -> None:
    idle = [_solid((100, 100, 100))]
    walk = [_solid((255, 0, 0)), _solid((0, 255, 0))]
    sp = AnimatedSprite(idle, fps=2.0, clips={"idle": idle, "walk": walk})
    sp.play("walk")
    assert sp.current_clip == "walk"
    assert len(sp.frames) == 2

    shape = SpriteShape(sp, 10, 10, w=32, h=32)
    c = Canvas(64, 64, background="#000000")
    c.add(shape)
    img0 = c.render_frame()
    assert img0.getpixel((20, 20)) == (255, 0, 0, 255)
