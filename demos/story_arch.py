"""Phase 6 demo (v0.2): narrated architecture walkthrough with camera, spotlight, and captions."""

from pathlib import Path

import pv_render  # noqa: F401 - attaches Canvas.render
from pv_anim import Canvas
from pv_core import Text
from pv_diagram import Arrow, DbNode, ModuleNode, ServiceNode, row
from pv_focus import Story

OUT_DIR = Path(__file__).resolve().parent / "out"


def build_story() -> Story:
    canvas = Canvas(1280, 720, background="#0f172a", fps=24, duration=1.0)
    canvas.add(Text("Architecture Walkthrough", 640, 56, size=34, color="#f8fafc", anchor="ma"))

    mod_a = ModuleNode("API Gateway", subtitle="Auth & Rate Limit", w=210, h=96)
    mod_b = ServiceNode("Order Service", subtitle="Validation & Pricing", w=210, h=96)
    mod_c = DbNode("Postgres DB", subtitle="Durable Storage", w=210, h=106)
    row([mod_a, mod_b, mod_c], x=170, y=300, gap=155)
    canvas.add(mod_a)
    canvas.add(mod_b)
    canvas.add(mod_c)

    ab = Arrow(mod_a, "E", mod_b, "W", label="POST /orders", stroke="#38bdf8", stroke_width=4)
    bc = Arrow(mod_b, "E", mod_c, "W", label="COMMIT", stroke="#10b981", stroke_width=4)
    canvas.add(ab)
    canvas.add(bc)

    story = (
        Story(canvas)
        .step(focus=mod_a, note="Step 1: request arrives at API Gateway", dur=1.6, zoom=True)
        .zoom(None, dur=0.7)
        .link(ab, grow=1.0, packet=True)
        .step(focus=mod_b, note="Step 2: Order Service validates & prices", dur=1.6, zoom=True)
        .zoom(None, dur=0.7)
        .link(bc, grow=1.0, packet=True)
        .step(focus=mod_c, note="Step 3: transaction committed to Postgres", dur=1.4, zoom=True)
        .zoom(None, dur=0.8)
        .caption("Full architecture — narrated by pv-focus", dur=1.2)
    )
    story.build()
    return story


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    story = build_story()
    story.canvas.save_frame(OUT_DIR / "story_arch_mid.png", t=0.9)
    out = story.play(OUT_DIR / "story_arch.mp4")
    print(f"Saved {out} (duration={story.duration:.1f}s)")


if __name__ == "__main__":
    main()
