"""Sample 4: Narrated microservices spotlight walkthrough (pv-focus Story)."""

from pathlib import Path

import pv_render  # noqa: F401 - attaches Canvas.render
from pv_anim import Canvas
from pv_core import Text
from pv_diagram import Arrow, DbNode, ModuleNode, ServiceNode, row
from pv_focus import Story

OUT_DIR = Path(__file__).resolve().parent / "output"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(1280, 720, background="#0f172a", fps=24, duration=1.0)
    canvas.add(Text("Checkout Walkthrough", 640, 52, size=34, color="#f8fafc", anchor="ma"))

    cart = ModuleNode("Cart UI", subtitle="React Client", w=200, h=96)
    pay = ServiceNode("Payment API", subtitle="Stripe / Idempotent", w=210, h=96)
    ledger = DbNode("Ledger DB", subtitle="ACID Transactions", w=200, h=106)
    row([cart, pay, ledger], x=180, y=300, gap=155)
    canvas.add(cart)
    canvas.add(pay)
    canvas.add(ledger)

    a1 = Arrow(cart, "E", pay, "W", label="charge()", stroke="#38bdf8", stroke_width=4)
    a2 = Arrow(pay, "E", ledger, "W", label="record tx", stroke="#10b981", stroke_width=4)
    canvas.add(a1)
    canvas.add(a2)

    story = (
        Story(canvas)
        .step(focus=cart, note="1. Customer clicks Pay in Cart UI", dur=1.4, zoom=True)
        .zoom(None, dur=0.6)
        .link(a1, grow=0.9, packet=True)
        .step(focus=pay, note="2. Payment API charges idempotently", dur=1.4, zoom=True)
        .zoom(None, dur=0.6)
        .link(a2, grow=0.9, packet=True)
        .step(focus=ledger, note="3. Ledger DB records the ACID transaction", dur=1.4, zoom=True)
        .zoom(None, dur=0.7)
        .caption("Checkout complete!", dur=1.0)
    )
    out = story.play(OUT_DIR / "04_spotlight_story.mp4")
    print(f"Saved {out} (duration={story.duration:.1f}s)")


if __name__ == "__main__":
    main()
