# pv-focus

Narration layer over `pv-diagram` + `pv-anim`: animated camera transforms, spotlight dimming, screen-space captions, and declarative `Story` timelines.

## Public API

| Symbol | Purpose |
|---|---|
| `Camera` | Canvas-level translate + zoom transform (`pan_to`, `zoom_to`, `reset`, `follow`, `add_caption`). |
| `highlight(canvas, targets, start, dur, ...)` | Dim non-focused shapes via opacity keyframes. |
| `dim(shape, start, dur, ...)` | Temporarily dim a single shape. |
| `Story` | Declarative walkthrough builder (`step`, `link`, `zoom`, `caption`, `build`, `play`). |

## Example

```python
from pv_focus import Story

story = (
    Story(canvas)
    .step(focus=mod_a, note="Step 1: request arrives", dur=1.5)
    .link(arrow_ab, grow=1.0, packet=True)
    .zoom(None, dur=0.8)
)
story.play("walkthrough.mp4")
```
