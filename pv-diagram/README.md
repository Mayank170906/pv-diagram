# pv-diagram

Software-engineering diagram primitives, animated connectors, deterministic layouts, and builders over `pv-core` + `pv-anim`.

## Public API

| Symbol | Purpose |
|---|---|
| `ModuleNode`, `ClassNode`, `ServiceNode`, `DbNode`, `ActorNode` | Diagram nodes with `anchor(name, t=...)` (`center`, `N/E/S/W/NE/NW/SE/SW`). |
| `Arrow` | Animated connector supporting `straight`, `elbow`, `bezier` routing, `solid`/`dotted` style, `grow(start, end)`, and `packet(start, end)`. |
| `row`, `column`, `grid`, `tree` | Deterministic layout helpers. |
| `build_architecture`, `build_component`, `build_sequence`, `build_dataflow`, `build_class` | Dict-driven diagram builders. |
| `polyline_arc_lengths`, `slice_polyline`, `point_at_fraction` | Cumulative arc-length geometry helpers. |

## Example

```python
from pv_anim import Canvas
from pv_diagram import Arrow, DbNode, ModuleNode, row

c = Canvas(1280, 720, duration=3.0)
a, b = ModuleNode("API"), DbNode("DB")
row([a, b], x=300, y=300, gap=220)
c.add(a); c.add(b)
c.add(Arrow(a, "E", b, "W", label="SQL").grow(0.3, 1.5).packet(1.6, 2.6))
```
