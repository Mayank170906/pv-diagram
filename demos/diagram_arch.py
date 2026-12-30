"""Phase 5 demo: 3-module architecture with sequential growing arrows and a moving packet."""

from pathlib import Path

import pv_render  # noqa: F401 - attaches Canvas.render
from pv_anim import Canvas
from pv_core import Text
from pv_diagram import Arrow, DbNode, ModuleNode, ServiceNode, row

OUT_DIR = Path(__file__).resolve().parent / "out"


def build_scene() -> Canvas:
    canvas = Canvas(1280, 720, background="#0f172a", fps=30, duration=4.5)
    canvas.add(Text("pv-diagram architecture demo", 640, 64, size=36, color="#f8fafc", anchor="ma"))

    mod_a = ModuleNode("API Gateway", subtitle="REST / Auth", w=220, h=100)
    mod_b = ServiceNode("Order Service", subtitle="Domain Logic", w=220, h=100)
    mod_c = DbNode("Postgres DB", subtitle="Orders & Events", w=220, h=110)

    row([mod_a, mod_b, mod_c], x=160, y=300, gap=150)
    canvas.add(mod_a)
    canvas.add(mod_b)
    canvas.add(mod_c)

    ab = (
        Arrow(mod_a, "E", mod_b, "W", label="createOrder", stroke="#38bdf8", stroke_width=4)
        .grow(0.4, 1.4)
        .packet(1.5, 2.5, color="#facc15", radius=7)
    )
    bc = (
        Arrow(mod_b, "E", mod_c, "W", label="INSERT", stroke="#10b981", stroke_width=4)
        .grow(1.8, 2.8)
        .packet(2.9, 3.8, color="#34d399", radius=7)
    )
    cb_dotted = Arrow(
        mod_c,
        "S",
        mod_a,
        "S",
        label="async webhook (dotted)",
        style="dotted",
        route="bezier",
        stroke="#a78bfa",
        stroke_width=3,
    ).grow(2.6, 4.0)

    canvas.add(ab)
    canvas.add(bc)
    canvas.add(cb_dotted)
    return canvas


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = build_scene()
    canvas.save_frame(OUT_DIR / "diagram_arch_final.png", t=4.2)
    out = canvas.render(OUT_DIR / "diagram_arch.mp4")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
