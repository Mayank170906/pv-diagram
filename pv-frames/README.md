# pv-frames

Minimal Godot-style frame-sequence sprites and flipbook sources for `paintvid`.

## Public API

| Symbol | Purpose |
|---|---|
| `AnimatedSprite` | Frame sequence with `fps`, `loop`, `update(dt)`, `.image`, `.finished`, `index_at(t)`, `frame_at(t)`. |
| `AnimatedSprite.from_images(...)` | Load frames from paths or PIL images. |
| `AnimatedSprite.from_sheet(src, rows, cols, ...)` | Slice a grid sprite sheet left-to-right, top-to-bottom. |
| `AnimatedSprite.from_callback(fn, n, ...)` | Generate `n` procedural frames via `fn(i) -> Image`. |
| `AnimatedSprite.play(name)` | Switch to a named clip and reset playback. |
| `SpriteShape` | `pv_core.Shape` wrapper rendering the active frame for time `t`. |

## Example

```python
from pv_frames import AnimatedSprite, SpriteShape

sp = AnimatedSprite.from_sheet("assets/sprite_strip.png", rows=2, cols=4, fps=8)
shape = SpriteShape(sp, x=100, y=100, w=160, h=160)
```
