"""Phase 3 demo: 12-frame procedural spinning square + 4x2 sprite strip."""

from pathlib import Path

from PIL import Image as PILImage
from PIL import ImageDraw
from pv_anim import Canvas
from pv_core import Text
from pv_frames import AnimatedSprite, SpriteShape

ROOT = Path(__file__).resolve().parent.parent
STRIP_PATH = ROOT / "assets" / "sprite_strip.png"
OUT_DIR = ROOT / "demos" / "out"


def _ensure_sprite_strip() -> Path:
    if not STRIP_PATH.exists():
        STRIP_PATH.parent.mkdir(parents=True, exist_ok=True)
        cols, rows, cell = 4, 2, 96
        sheet = PILImage.new("RGBA", (cols * cell, rows * cell), (0, 0, 0, 0))
        d = ImageDraw.Draw(sheet)
        for i in range(rows * cols):
            r, c = divmod(i, cols)
            ox, oy = c * cell, r * cell
            bounce = abs(4 - i) * 4
            hue = (
                (56 + i * 24) % 255,
                (189 - i * 10) % 255,
                (248 - i * 12) % 255,
                255,
            )
            d.rounded_rectangle(
                (ox + 18, oy + 18 + bounce, ox + cell - 18, oy + cell - 18 + bounce),
                radius=14,
                fill=hue,
                outline=(248, 250, 252, 255),
                width=3,
            )
            d.ellipse((ox + 34, oy + 36 + bounce, ox + 44, oy + 46 + bounce), fill=(15, 23, 42))
            d.ellipse((ox + 52, oy + 36 + bounce, ox + 62, oy + 46 + bounce), fill=(15, 23, 42))
        sheet.save(STRIP_PATH)
    return STRIP_PATH


def _draw_spinner(i: int) -> PILImage.Image:
    size = 160
    img = PILImage.new("RGBA", (size, size), (0, 0, 0, 0))
    sq = PILImage.new("RGBA", (110, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(sq)
    d.rounded_rectangle((8, 8, 102, 102), radius=18, fill=(16, 185, 129, 255), width=4)
    d.rectangle((46, 12, 64, 30), fill=(250, 204, 21, 255))
    rot = sq.rotate(-i * 30, resample=PILImage.Resampling.BICUBIC, expand=True)
    img.alpha_composite(rot, ((size - rot.width) // 2, (size - rot.height) // 2))
    return img


def build_scene() -> Canvas:
    strip_path = _ensure_sprite_strip()
    canvas = Canvas(1280, 720, background="#0f172a", fps=24, duration=3.0)
    canvas.add(Text("pv-frames flipbook demo", 640, 60, size=36, color="#f8fafc", anchor="ma"))

    spinner = AnimatedSprite.from_callback(_draw_spinner, n=12, fps=12, loop=True)
    sheet_sprite = AnimatedSprite.from_sheet(strip_path, rows=2, cols=4, fps=8, loop=True)

    canvas.add(SpriteShape(spinner, 260, 220, w=240, h=240))
    canvas.add(Text("Procedural 12-frame spin", 380, 490, size=22, color="#94a3b8", anchor="ma"))

    canvas.add(SpriteShape(sheet_sprite, 760, 220, w=240, h=240))
    canvas.add(Text("4x2 sprite sheet slice", 880, 490, size=22, color="#94a3b8", anchor="ma"))
    return canvas


def main() -> None:
    import pv_render  # noqa: F401 - attaches Canvas.render

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = build_scene()
    for t in (0.0, 0.5):
        out = canvas.save_frame(OUT_DIR / f"frames_t{str(t).replace('.', '_')}.png", t=t)
        print(f"Saved {out}")
    mp4 = canvas.render(OUT_DIR / "frames_flipbook.mp4")
    gif = canvas.render(OUT_DIR / "frames_flipbook.gif", fps=12)
    print(f"Saved {mp4}")
    print(f"Saved {gif}")


if __name__ == "__main__":
    main()
