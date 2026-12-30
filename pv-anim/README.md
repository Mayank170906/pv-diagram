# pv-anim

Keyframes, easing curves, visibility windows, and time-based timeline layered on top of `pv-core`.

## Public API

| Symbol | Purpose |
|---|---|
| `linear`, `ease_in`, `ease_out`, `ease_in_out`, `ease_in_cubic`, `ease_out_cubic`, `hold` | Easing curves mapping `u` in `[0, 1]` to `[0, 1]`. |
| `get_easing(name_or_fn)` | Resolve an easing name or callable. |
| `interpolate(a, b, u)` | Interpolate numbers, RGBA colors, numeric tuples/lists, or hold booleans/unknowns. |
| `KeyframeTrack` | Sorted `(t, value)` keyframes with `value_at(t)`. |
| `Canvas` | Animated `pv_core.Canvas` subclass with `fps`, `duration`, and `render_frame(t)`. |
| `Shape.animate / set / show / visible_at / value_at / resolve` | Attached onto `pv_core.Shape` when `pv_anim` is imported. |

## Example

```python
from pv_anim import Canvas
from pv_core import Circle

c = Canvas(640, 360, duration=2.0)
dot = Circle(100, 180, 30, fill="#38bdf8").animate("cx", [(0, 100), (2, 540)])
c.add(dot)
c.save_frame("mid.png", t=1.0)
```
