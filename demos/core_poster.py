"""Phase 1 demo: static poster drawn with pv-core."""

from pathlib import Path as FilePath

from PIL import Image as PILImage
from PIL import ImageDraw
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
)

ROOT = FilePath(__file__).resolve().parent.parent
ASSET_PATH = ROOT / "assets" / "sample_badge.png"
OUT_PATH = ROOT / "demos" / "out" / "core_poster.png"


def _ensure_sample_asset() -> FilePath:
    if not ASSET_PATH.exists():
        ASSET_PATH.parent.mkdir(parents=True, exist_ok=True)
        img = PILImage.new("RGBA", (96, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((4, 4, 91, 91), radius=20, fill=(56, 189, 248, 255))
        d.ellipse((24, 24, 72, 72), fill=(15, 23, 42, 255))
        d.polygon([(42, 34), (42, 62), (66, 48)], fill=(56, 189, 248, 255))
        img.save(ASSET_PATH)
    return ASSET_PATH


def main() -> None:
    asset = _ensure_sample_asset()

    canvas = Canvas(1280, 720, background="#0f172a")
    canvas.add(Rect(40, 40, 1200, 640, fill="#111827", stroke="#334155", stroke_width=2, radius=24))
    canvas.add(Image(asset, 80, 76, w=68, h=68), z=2)
    canvas.add(
        Text("paintvid / pv-core poster", 168, 86, size=40, color="#f8fafc", anchor="la"),
        z=2,
    )
    canvas.add(
        Text("Static primitives • bezier path • text • image", 168, 134, size=20, color="#94a3b8"),
        z=2,
    )

    canvas.add(Line(80, 182, 1200, 182, stroke="#334155", stroke_width=2))

    # Row of primitive shapes
    canvas.add(Rect(90, 240, 220, 140, fill="#0284c7", stroke="#7dd3fc", stroke_width=3, radius=18))
    canvas.add(Circle(460, 310, 72, fill="#10b981", stroke="#a7f3d0", stroke_width=3))
    canvas.add(Ellipse(600, 245, 210, 130, fill="#8b5cf6", stroke="#ddd6fe", stroke_width=3))
    canvas.add(
        Polygon(
            [(950, 235), (1070, 310), (1025, 385), (875, 385), (830, 310)],
            fill="#f59e0b",
            stroke="#fde68a",
            stroke_width=3,
        )
    )

    # Smooth cubic bezier ribbon
    wave = (
        Path()
        .move_to(110, 520)
        .cubic_to(320, 410, 520, 620, 760, 500)
        .cubic_to(930, 420, 1060, 560, 1170, 480)
    )
    canvas.add(PathShape(wave, stroke="#38bdf8", stroke_width=6))

    # Labels
    canvas.add(Text("Rect", 200, 405, size=18, color="#e2e8f0", anchor="ma"))
    canvas.add(Text("Circle", 460, 405, size=18, color="#e2e8f0", anchor="ma"))
    canvas.add(Text("Ellipse", 705, 405, size=18, color="#e2e8f0", anchor="ma"))
    canvas.add(Text("Polygon", 950, 405, size=18, color="#e2e8f0", anchor="ma"))

    canvas.add(
        Text(
            "Phase 1 Complete — RGBA layered rendering",
            640,
            610,
            size=22,
            color="#0f172a",
            anchor="ma",
            bg="#38bdf8",
            bg_padding=12,
            bg_radius=12,
        ),
        z=5,
    )

    saved = canvas.save_frame(OUT_PATH)
    print(f"Saved {saved}")


if __name__ == "__main__":
    main()
