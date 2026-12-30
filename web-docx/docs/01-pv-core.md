# `pv-core` — Static Canvas, Shapes, Paths & Colors

**Dependencies:** `pillow`  
**Import:** `from pv_core import Canvas, Rect, Circle, Ellipse, Polygon, Line, Text, Image, Path, PathShape, Shape, parse_color`

`pv-core` is the pure "paint only" foundation. It has zero concepts of time, animation, or video encoding.

## 1. Color Parser (`pv_core.color`)

```python
parse_color(value) -> tuple[int, int, int, int] | None
```

Supported input formats:
- `None` → `None`
- `#rgb`, `#rgba`, `#rrggbb`, `#rrggbbaa`
- `rgb(r, g, b)`
- `rgba(r, g, b, a)` — accepts `a` as float `0.0..1.0` **or** integer `0..255`
- Named colors (all Pillow `ImageColor` names + `transparent`, `none`)
- 3-tuples `(r, g, b)` or 4-tuples `(r, g, b, a)`

## 2. Vector Paths (`pv_core.path`)

```python
path = (
    Path()
    .move_to(100, 300)
    .line_to(220, 300)
    .quad_to(320, 180, 420, 300)
    .cubic_to(520, 420, 620, 180, 720, 300)
    .close()
)
points = path.sample(steps=24)  # list[tuple[float, float]]
```

## 3. Shapes (`pv_core.shapes`)

All shapes inherit from `Shape` and accept: `fill`, `stroke`, `stroke_width`, `opacity` (`0..1`), `radius`, `scale`, `rotation` (degrees), and `z`.

| Class | Signature | Notes |
|---|---|---|
| `Rect` | `Rect(x, y, w, h, fill=..., stroke=..., stroke_width=0, radius=0, ...)` | Uses `rounded_rectangle` when `radius > 0`. |
| `Circle` | `Circle(cx, cy, r, fill=..., stroke=..., stroke_width=0, ...)` | Centered at `(cx, cy)`. |
| `Ellipse` | `Ellipse(x, y, w, h, fill=..., stroke=..., stroke_width=0, ...)` | Bounded by `(x, y, x+w, y+h)`. |
| `Polygon` | `Polygon(points, fill=..., stroke=..., stroke_width=0, ...)` | `points`: list of `(x, y)`. |
| `Line` | `Line(x1, y1, x2, y2, stroke="white", stroke_width=2, ...)` | Straight line segment. |
| `Text` | `Text(text, x, y, font=None, size=24, color="white", anchor="la", bg=None, bg_padding=6, bg_radius=0, stroke=None, stroke_width=0)` | Font fallback: provided path → DejaVuSans/Arial/SegoeUI → Pillow default. Has `.measure() -> (w, h)`. |
| `Image` | `Image(source, x, y, w=None, h=None, ...)` | Accepts file path or `PIL.Image`. Caches resized RGBA copy by `(w, h)`. |
| `PathShape` | `PathShape(path, fill=None, stroke="white", stroke_width=2, closed=None, steps=24, ...)` | Renders sampled `Path`. |

### Rendering Pipeline inside `Shape.render`
1. Skip if `opacity <= 0`.
2. Compute `_bounds(p)` and allocate a padded offscreen RGBA layer.
3. Call `_draw(draw, layer, p, offset)`.
4. Apply **opacity** → **scale** → **rotation** around the bounding-box center.
5. `alpha_composite` onto the destination canvas image.

## 4. Canvas (`pv_core.canvas`)

```python
canvas = Canvas(width=1280, height=720, background="#0f172a")
canvas.add(shape, z=None)   # sorted by (z, insertion_order)
img = canvas.render_frame() # PIL.Image (RGBA)
canvas.save_frame("poster.png")
```
