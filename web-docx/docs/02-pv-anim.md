# `pv-anim` — Easing, Keyframes & Timeline

**Dependencies:** `pv-core`  
**Import:** `from pv_anim import Canvas, KeyframeTrack, interpolate, normalize_keyframes, get_easing`

`pv-anim` adds time to `pv-core` shapes without changing `pv-core`'s API. Importing `pv_anim` automatically attaches animation methods onto `pv_core.Shape`.

## 1. Easing Curves (`pv_anim.easing`)

| Name | Behavior |
|---|---|
| `linear` | Constant speed `u`. |
| `ease_in` | Quadratic slow start `u^2`. |
| `ease_out` | Quadratic slow end `1 - (1 - u)^2`. |
| `ease_in_out` | Smooth S-curve (default). |
| `ease_in_cubic` | Cubic slow start `u^3`. |
| `ease_out_cubic` | Cubic slow end `1 - (1 - u)^3`. |
| `hold` | Holds start value until `u >= 1.0`, then jumps. |

Use `get_easing(name_or_fn)` to resolve by string or pass your own `Callable[[float], float]`.

## 2. Value Interpolation (`pv_anim.keyframes`)

`interpolate(a, b, u)` supports:
- **Numbers** (`int`, `float`): linear lerp.
- **Color strings**: parsed to RGBA tuples and interpolated per channel.
- **Numeric tuples / lists** of equal length: element-wise lerp.
- **Booleans / unknown types**: hold `a` until `u >= 1.0`, then switch to `b`.

## 3. Shape Animation Methods

```python
orb = Rect(140, 220, 120, 120, fill="#06b6d4", radius=24)
orb.animate("x", [(0.0, 140), (2.0, 1020), (4.0, 140)], ease="ease_in_out")
orb.animate("fill", [(0.0, "#06b6d4"), (2.0, "#facc15"), (4.0, "#06b6d4")])
orb.animate("rotation", [(0.0, 0), (4.0, 360)], ease="linear")
orb.show(start=0.0, end=4.0)  # inclusive visibility window
```

| Method | Purpose |
|---|---|
| `shape.animate(prop, keyframes, ease="ease_in_out")` | Register a `KeyframeTrack` for `prop`. Returns `self`. |
| `shape.set(**props)` | Update static props. Returns `self`. |
| `shape.show(start=0.0, end=None)` | Set visibility window (`start <= t <= end`). Returns `self`. |
| `shape.visible_at(t)` | Return `bool` indicating whether shape renders at `t`. |
| `shape.value_at(prop, t)` | Resolve a single property at time `t`. |
| `shape.resolve(t)` | Return full resolved prop dict at time `t`. |

## 4. Animated `Canvas` (`pv_anim.timeline`)

```python
canvas = Canvas(1280, 720, background="#0f172a", fps=30, duration=4.0)
canvas.add(orb)
frame = canvas.render_frame(t=2.0)   # PIL.Image (RGBA)
canvas.save_frame("mid.png", t=2.0)
```

Note: `pv_anim.Canvas.render_frame(t)` injects `"_t": t` into the resolved props dict so time-aware shapes (`SpriteShape`, `Arrow`) work without depending on `pv-anim` directly.
