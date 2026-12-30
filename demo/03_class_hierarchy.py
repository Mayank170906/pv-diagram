"""Sample 3: Deterministic UML class hierarchy rendered as a crisp PNG."""

from pathlib import Path

from pv_core import Canvas, Text
from pv_diagram import Arrow, ClassNode, tree

OUT_DIR = Path(__file__).resolve().parent / "output"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(1280, 720, background="#0f172a")
    canvas.add(Text("paintvid Shape Hierarchy", 640, 48, size=34, color="#f8fafc", anchor="ma"))

    root = ClassNode("Shape", subtitle="render(), _bounds()", w=220, h=92)
    rect = ClassNode("Rect", subtitle="x, y, w, h, radius", w=180, h=86)
    circle = ClassNode("Circle", subtitle="cx, cy, r", w=180, h=86)
    text = ClassNode("Text", subtitle="text, font, size", w=180, h=86)
    dnode = ClassNode("DiagramNode", subtitle="anchor(name, t)", w=200, h=86)
    mod = ClassNode("ModuleNode", subtitle="top accent", w=160, h=80)
    db = ClassNode("DbNode", subtitle="cylinder", w=160, h=80)

    tree(
        root,
        {
            root: [rect, circle, text, dnode],
            dnode: [mod, db],
        },
        x=640,
        y=130,
        gap_x=50,
        gap_y=115,
    )

    for node in (root, rect, circle, text, dnode, mod, db):
        canvas.add(node)

    for child in (rect, circle, text, dnode):
        canvas.add(Arrow(child, "N", root, "S", route="elbow", stroke="#a78bfa", stroke_width=2.5))
    for child in (mod, db):
        canvas.add(Arrow(child, "N", dnode, "S", route="elbow", stroke="#38bdf8", stroke_width=2.5))

    out = canvas.save_frame(OUT_DIR / "03_class_hierarchy.png")
    print(f"Saved {out}")


if __name__ == "__main__":
    main()
