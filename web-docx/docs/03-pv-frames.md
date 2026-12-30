# `pv-frames` — Godot-Style Frame-Sequence Sprites

**Dependencies:** `pv-core`  
**Import:** `from pv_frames import AnimatedSprite, SpriteShape`

Minimal frame-based animation (flipbooks, sprite strips, procedural sequences) with named clips and no state machine.

## 1. Creating an `AnimatedSprite`

### From a list of image files or `PIL.Image` objects
```python
sprite = AnimatedSprite.from_images(["f0.png", "f1.png", "f2.png"], fps=12, loop=True)
```

### From a grid sprite sheet (left-to-right, top-to-bottom)
```python
sprite = AnimatedSprite.from_sheet("assets/sprite_strip.png", rows=2, cols=4, fps=8, loop=True)
```

### From a procedural callback
```python
def draw_frame(i: int) -> PIL.Image.Image:
    # Draw frame index i (0..n-1)
    ...

sprite = AnimatedSprite.from_callback(draw_frame, n=12, fps=12, loop=True)
```

## 2. Playback & Named Clips

| Member | Description |
|---|---|
| `sprite.fps` | Frames per second. |
| `sprite.loop` | `True` loops continuously; `False` stops on final frame and sets `finished = True`. |
| `sprite.update(dt)` | Advances internal clock by `dt` seconds and returns the current frame image. |
| `sprite.image` | Current `PIL.Image` (RGBA). |
| `sprite.frame_index` | Active frame index. |
| `sprite.finished` | `True` when a non-looping sprite reaches its last frame. |
| `sprite.index_at(t)` | Deterministic frame index for timestamp `t`. |
| `sprite.frame_at(t)` | Deterministic `PIL.Image` for timestamp `t`. |
| `sprite.play(name)` | Switch to a named clip from `clips={...}` and reset playback. |
| `sprite.reset()` | Reset clock, frame index, and `finished`. |

## 3. Placing on a Timeline (`SpriteShape`)

```python
from pv_anim import Canvas
from pv_frames import AnimatedSprite, SpriteShape

canvas = Canvas(1280, 720, fps=24, duration=3.0)
sp = AnimatedSprite.from_sheet("assets/sprite_strip.png", rows=2, cols=4, fps=8)
canvas.add(SpriteShape(sp, x=520, y=240, w=240, h=240, start=0.0, opacity=1.0, scale=1.0, rotation=0.0))
```

`SpriteShape` derives its active frame from `_t - sprite_start`, so it composes seamlessly with `pv-anim` keyframes (`x`, `y`, `opacity`, `scale`, `rotation`, `show`).
