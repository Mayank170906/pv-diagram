# pv-core

Static canvas, shapes, paths, and color parsing for `paintvid`. No time or animation concepts live here.

## Public API

| Symbol | Purpose |
|---|---|
| `parse_color(value)` | Parse `#hex`, `rgb()`, `rgba()`, named colors, or tuples into `(r, g, b, a)`. |
| `Path` | Vector path builder (`move_to`, `line_to`, `quad_to`, `cubic_to`, `close`, `sample`). |
| `Shape` | Base drawable rendered onto an offscreen RGBA layer with opacity/scale/rotation hooks. |
| `Rect`, `Circle`, `Ellipse`, `Polygon`, `Line` | Basic geometric shapes. |
| `Text` | Text element with font fallback, anchor, optional background pill, and `measure()`. |
| `Image` | Raster image shape with cached resizing. |
| `PathShape` | Renders a sampled `Path` with optional fill and stroke. |
| `Canvas` | RGBA canvas with z-ordered `add()`, `render_frame()`, and `save_frame()`. |

## Example

```python
from pv_core import Canvas, Rect, Text

canvas = Canvas(640, 360, background="#0f172a")
canvas.add(Rect(40, 40, 560, 280, fill="#1e293b", radius=16))
canvas.add(Text("Hello paintvid", 320, 180, size=36, color="#38bdf8", anchor="mm"))
canvas.save_frame("out.png")
```
