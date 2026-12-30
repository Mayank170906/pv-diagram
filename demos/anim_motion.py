"""Phase 2 demo: animated circle moving, recoloring, and rotating + fading rect."""

from pathlib import Path

from pv_anim import Canvas
from pv_core import Circle, Rect, Text

OUT_DIR = Path(__file__).resolve().parent / "out"


def build_scene() -> Canvas:
    canvas = Canvas(1280, 720, background="#0f172a", fps=30, duration=4.0)

    canvas.add(Text("pv-anim motion demo", 640, 60, size=36, color="#f8fafc", anchor="ma"))

    badge = Rect(440, 440, 400, 120, fill="#1e293b", stroke="#38bdf8", stroke_width=3, radius=20)
    badge.animate("opacity", [(0.0, 0.15), (2.0, 1.0), (4.0, 0.7)], ease="ease_in_out")
    canvas.add(badge)

    label = Text("Fade + Motion + Color", 640, 500, size=24, color="#e2e8f0", anchor="mm")
    label.animate("opacity", [(0.0, 0.15), (2.0, 1.0), (4.0, 0.7)], ease="ease_in_out")
    canvas.add(label)

    orb = Rect(140, 220, 120, 120, fill="#06b6d4", stroke="#f8fafc", stroke_width=4, radius=24)
    orb.animate("x", [(0.0, 140), (2.0, 1020), (4.0, 140)], ease="ease_in_out")
    orb.animate("fill", [(0.0, "#06b6d4"), (2.0, "#facc15"), (4.0, "#06b6d4")], ease="ease_in_out")
    orb.animate("rotation", [(0.0, 0), (4.0, 360)], ease="linear")
    orb.animate("scale", [(0.0, 0.9), (2.0, 1.25), (4.0, 0.9)], ease="ease_in_out")
    canvas.add(orb, z=2)

    dot = Circle(200, 280, 18, fill="#0f172a")
    dot.animate("cx", [(0.0, 200), (2.0, 1080), (4.0, 200)], ease="ease_in_out")
    canvas.add(dot, z=3)

    return canvas


def main() -> None:
    import pv_render  # noqa: F401 - attaches Canvas.render

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = build_scene()
    for t in (0.0, 2.0, 4.0):
        out = canvas.save_frame(OUT_DIR / f"anim_t{int(t)}.png", t=t)
        print(f"Saved {out}")
    mp4 = canvas.render(OUT_DIR / "anim_motion.mp4")
    gif = canvas.render(OUT_DIR / "anim_motion.gif", fps=15)
    print(f"Saved {mp4}")
    print(f"Saved {gif}")


if __name__ == "__main__":
    main()
