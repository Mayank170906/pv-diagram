# `pv-render` — MP4 & GIF Video Backend

**Dependencies:** `pv-core`, `pv-anim`, `pv-frames`, `numpy`, `imageio`, `imageio-ffmpeg`  
**Import:** `import pv_render` (or `from pv_render import render, write_mp4, write_gif`)

Importing `pv_render` automatically attaches `.render(...)` onto `pv_anim.Canvas`.

## API

| Function / Method | Signature | Notes |
|---|---|---|
| `Canvas.render` | `canvas.render(path, start=0.0, end=None, fps=None, quality=8, progress_every=30, on_progress=None)` | Dispatches by extension: `.mp4/.mov/.mkv/.webm`, `.gif`, `.png`. |
| `write_mp4` | `write_mp4(canvas, path, ...)` | Uses `libx264`, `quality=8`, `macro_block_size=1`, RGB numpy arrays. |
| `write_gif` | `write_gif(canvas, path, ...)` | Uses Pillow `save_all=True`, `loop=0`, `duration=round(1000/fps)`. |
| `render` | `render(canvas, path, ...)` | Standalone dispatcher function. |

## Example

```python
import pv_render  # attaches Canvas.render
from pv_anim import Canvas
from pv_core import Circle

c = Canvas(1280, 720, background="#0f172a", fps=30, duration=3.0)
c.add(Circle(200, 360, 40, fill="#38bdf8").animate("cx", [(0, 200), (3, 1080)]))
c.render("out.mp4")                  # H.264 MP4
c.render("out.gif", fps=15)          # Looping GIF
c.render("thumb.png", start=1.5)     # Single frame PNG
```

## Troubleshooting

- If `imageio-ffmpeg` is missing, `write_mp4` raises a `RuntimeError` with the exact install hint:
  `uv add --package pv-render imageio imageio-ffmpeg`.
- Use `progress_every=0` to silence console frame logging in scripts or tests.
- You can pass a custom `on_progress=lambda current, total: ...` callback for UI/progress bars.
