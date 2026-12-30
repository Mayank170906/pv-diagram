# `pv-diagram` — Nodes, Animated Connectors, Layouts & Builders

**Dependencies:** `pv-core`, `pv-anim`  
**Import:** `from pv_diagram import ModuleNode, ClassNode, ServiceNode, DbNode, ActorNode, Arrow, row, column, grid, tree, build_architecture, build_component, build_sequence, build_dataflow, build_class`

## 1. Node Types

All nodes inherit from `DiagramNode(Shape)` and support `label`, `subtitle`, `x`, `y`, `w`, `h`, `fill`, `stroke`, `accent`, `stroke_width`, `radius`, `text_color`, `subtitle_color`, `font_size`, `subtitle_size`, `opacity`, `z`.

| Node Class | Visual Style | Default Accent |
|---|---|---|
| `ModuleNode` | Rounded box with top accent bar | `#38bdf8` (cyan) |
| `ClassNode` | UML-style box with header divider line | `#a78bfa` (purple) |
| `ServiceNode` | Pill box with left status dot | `#10b981` (emerald) |
| `DbNode` | Database cylinder (top & bottom ellipses) | `#f59e0b` (amber) |
| `ActorNode` | Stick-figure icon with label below | `#e2e8f0` (slate) |

### Anchor Points

Every node implements `node.anchor(name="center", t=None) -> (x, y)` for:
`center`, `C`, `N`, `E`, `S`, `W`, `NE`, `NW`, `SE`, `SW`.

When `t` is passed, anchors resolve through `node.resolve(t)` so **arrows automatically follow moving nodes**.

## 2. Animated Connectors (`Arrow`)

```python
arrow = (
    Arrow(
        mod_a, "E",
        mod_b, "W",
        label="POST /orders",
        style="solid",         # "solid" | "dotted"
        route="straight",      # "straight" | "elbow" | "bezier"
        arrow_head=True,
        stroke="#38bdf8",
        stroke_width=3.0,
    )
    .grow(0.4, 1.4, ease="ease_in_out")
    .packet(1.5, 2.5, color="#facc15", radius=6.0, ease="linear")
)
```

Geometry helpers exported for custom math/tests:
- `polyline_arc_lengths(pts) -> list[float]`
- `slice_polyline(pts, fraction) -> list[Point]`
- `point_at_fraction(pts, fraction) -> Point`

## 3. Deterministic Layouts

No force-directed layout or randomness — every layout produces exact reproducible coordinates:

- `row(items, x=100, y=300, gap=120)`
- `column(items, x=540, y=100, gap=60)`
- `grid(items, rows=None, cols=None, x=100, y=120, gap_x=80, gap_y=70)`
- `tree(root, children_map, x=640, y=90, gap_x=50, gap_y=120)`

## 4. High-Level Builders

All builders accept a dict spec and return `(canvas, nodes_dict, arrows_list)`:

- `build_architecture(spec, canvas=None)`
- `build_component(spec, canvas=None)`
- `build_sequence(spec, canvas=None)` — vertical lifelines + horizontal message arrows
- `build_dataflow(spec, canvas=None)`
- `build_class(spec, canvas=None)`
