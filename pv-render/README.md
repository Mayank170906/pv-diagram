# pv-render

MP4 (`imageio` + `imageio-ffmpeg`) and GIF (Pillow) video rendering backend for `paintvid`.

## Public API

| Symbol | Purpose |
|---|---|
| `render(canvas, path, ...)` | Dispatch by file extension (`.mp4`, `.gif`, `.png`). |
| `write_mp4(canvas, path, ...)` | Encode frames with `libx264`, `quality=8`, `macro_block_size=1`. |
| `write_gif(canvas, path, ...)` | Encode frames as a looping animated GIF. |
| `Canvas.render(...)` | Attached onto `pv_anim.Canvas` when `pv_render` is imported. |

## Example

```python
import pv_render  # attaches Canvas.render
from pv_anim import Canvas
from pv_core import Circle

c = Canvas(640, 360, fps=30, duration=2.0)
c.add(Circle(100, 180, 30, fill="#38bdf8").animate("cx", [(0, 100), (2, 540)]))
c.render("out.mp4")
```
