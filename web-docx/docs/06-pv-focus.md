# `pv-focus` — Camera, Spotlight & Story Walkthroughs

**Dependencies:** `pv-diagram`, `pv-anim`  
**Import:** `from pv_focus import Camera, Story, highlight, dim`

`pv-focus` turns static or growing diagrams into narrated, cinematic walkthrough videos.

## 1. `Camera` (Canvas-Level Transform)

When instantiated as `Camera(canvas)`, it attaches to `canvas.render_frame(t)`. Every frame is rendered at native resolution, cropped & resampled for translate/zoom, and then **screen-space captions** are drawn on top so text stays razor-sharp at any zoom level.

| Method | Purpose |
|---|---|
| `cam.pan_to(target, dur, start=None, ease="ease_in_out")` | Pan camera center to `(x, y)` or a `DiagramNode`. |
| `cam.zoom_to(target, dur, start=None, zoom=None, ease="ease_in_out")` | Zoom to a `DiagramNode`, `(x, y, w, h)` region, or `None`/`"reset"`. |
| `cam.reset(dur, start=None, ease="ease_in_out")` | Return smoothly to `zoom=1.0` centered on the canvas. |
| `cam.follow(node, start=0.0, end=None)` | Track a moving node's center anchor. |
| `cam.add_caption(text, start, end)` | Schedule a screen-space bottom caption pill. |
| `cam.state_at(t)` | Return `(cx, cy, zoom)` at time `t`. |

## 2. Spotlight Dimming

```python
from pv_focus import highlight, dim

highlight(canvas, mod_b, start=1.0, dur=2.0, dim_others=True, dim_level=0.32, fade=0.25)
dim(mod_a, start=1.0, dur=2.0, level=0.35, fade=0.25)
```

Animates opacity keyframes on non-focused shapes down to `dim_level`, holds, and smoothly restores them to their original opacity.

## 3. Declarative `Story`

```python
from pv_focus import Story

story = (
    Story(canvas)
    .step(focus=mod_a, note="Step 1: request arrives", dur=1.6, zoom=True)
    .zoom(None, dur=0.7)
    .link(arrow_ab, grow=1.0, packet=True)
    .step(focus=mod_b, note="Step 2: Order Service validates", dur=1.6, zoom=True)
    .zoom(None, dur=0.7)
    .caption("Full architecture overview", dur=1.2)
)
total_duration = story.build()
story.play("walkthrough.mp4")
```

- `story.build()` expands all events into camera keyframes, spotlight opacity tracks, arrow `grow`/`packet` windows, and caption overlays. It updates `canvas.duration` and returns the total duration.
- `story.play(out_path, **kwargs)` builds (if needed) and calls `canvas.render(...)`.
