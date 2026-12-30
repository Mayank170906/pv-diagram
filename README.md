# paintvid

A structured, script-driven video generator in Python whose flagship feature is animated technical and software-engineering diagrams.

Minimal, declarative, and Godot-inspired where helpful (frames/fps/loop) — no scene tree, no editor, no ECS, no physics.

## Dependency Graph

```text
pv-core
 ├── pv-anim
 ├── pv-frames
 ├── pv-render        (needs pv-core, pv-anim, pv-frames)
 └── pv-diagram       (needs pv-core, pv-anim)
       └── pv-focus   (needs pv-diagram, pv-anim)
             └── pv-dsl (needs everything)
```

## Packages

| Package | Purpose |
|---|---|
| `pv-core` | Static canvas, shapes, paths, and color parsing (`#hex`, `rgb()`, `rgba()`, names). |
| `pv-anim` | Easing curves, keyframes, visibility windows, and time-based timeline resolution. |
| `pv-frames` | Godot-style frame-sequence animation (`AnimatedSprite`, sheets, procedural callbacks). |
| `pv-render` | MP4 (`imageio-ffmpeg`) and GIF (Pillow) video rendering backend. |
| `pv-diagram` | Software-engineering diagram nodes, animated connectors, routing, deterministic layouts, and builders. |
| `pv-focus` | Camera transforms, spotlight dimming, and declarative story walkthroughs. |
| `pv-dsl` | Declarative JSON/YAML scene loader, templates, and CLI (`python -m pv_dsl`). |

## Workspace Commands (uv)

```bash
uv sync
uv run pytest
uv run ruff check .
uv build --package pv-core --out-dir dist/pv-core
```
