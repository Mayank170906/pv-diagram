# paintvid

[![PyPI version](https://img.shields.io/pypi/v/paintvid?color=38bdf8&label=PyPI)](https://pypi.org/project/paintvid/)
[![Python](https://img.shields.io/pypi/pyversions/paintvid?color=10b981)](https://pypi.org/project/paintvid/)
[![Ruff](https://img.shields.io/badge/code%20style-ruff-a78bfa)](https://docs.astral.sh/ruff/)
[![GitHub](https://img.shields.io/badge/GitHub-Mayank170906%2Fpv--diagram-0f172a?logo=github)](https://github.com/Mayank170906/pv-diagram)

A structured, script-driven video generator in Python whose flagship feature is **animated technical and software-engineering diagrams**.

Minimal, declarative, and Godot-inspired where helpful (frames/fps/loop) — **no scene tree, no editor, no ECS, no physics engine.**

> Developed by **Mayank Choudhary**  
> [PyPI](https://pypi.org/project/paintvid/) · [GitHub](https://github.com/Mayank170906/pv-diagram) · [LinkedIn](https://www.linkedin.com/in/mayank170906/) · [Instagram (@_roshan179)](https://www.instagram.com/_roshan179/)

---

## Install

```bash
pip install paintvid
```

Or with `uv`:

```bash
uv add paintvid
```

---

## Quick Start

### Python API (Animated Architecture Walkthrough)

```python
import pv_render  # attaches Canvas.render
from pv_anim import Canvas
from pv_diagram import Arrow, DbNode, ModuleNode, ServiceNode, row
from pv_focus import Story

canvas = Canvas(1280, 720, background="#0f172a", fps=24, duration=1.0)
api = ModuleNode("API Gateway", subtitle="REST / Auth", w=210, h=96)
svc = ServiceNode("Order Service", subtitle="Domain Logic", w=210, h=96)
db = DbNode("Postgres DB", subtitle="Durable Storage", w=210, h=106)

row([api, svc, db], x=170, y=300, gap=155)
canvas.add(api)
canvas.add(svc)
canvas.add(db)

ab = Arrow(api, "E", svc, "W", label="POST /orders", stroke="#38bdf8", stroke_width=4)
bc = Arrow(svc, "E", db, "W", label="COMMIT", stroke="#10b981", stroke_width=4)
canvas.add(ab)
canvas.add(bc)

Story(canvas) \
    .step(focus=api, note="Step 1: request arrives", dur=1.5, zoom=True) \
    .zoom(None, dur=0.7) \
    .link(ab, grow=1.0, packet=True) \
    .step(focus=svc, note="Step 2: Order Service validates", dur=1.5, zoom=True) \
    .zoom(None, dur=0.7) \
    .link(bc, grow=1.0, packet=True) \
    .play("walkthrough.mp4")
```

### CLI (JSON → MP4)

```bash
paintvid templates/architecture.json out.mp4
# or:
python -m pv_dsl templates/walkthrough.json out.mp4
```

---

## Architecture & Dependency Graph

```text
pv-core
 ├── pv-anim
 ├── pv-frames
 ├── pv-render        (needs pv-core, pv-anim, pv-frames)
 └── pv-diagram       (needs pv-core, pv-anim)
       └── pv-focus   (needs pv-diagram, pv-anim)
             └── pv-dsl (needs everything)
```

| Package | Purpose |
|---|---|
| `pv-core` | Static canvas, shapes (`Rect`, `Circle`, `Ellipse`, `Polygon`, `Line`, `Text`, `Image`, `PathShape`), Bezier paths, and color parsing. |
| `pv-anim` | Easing curves, keyframes, visibility windows, and time-based timeline resolution. |
| `pv-frames` | Godot-style frame-sequence animation (`AnimatedSprite`, sheet slicing, procedural callbacks, `SpriteShape`). |
| `pv-render` | MP4 (`imageio-ffmpeg`, `libx264`) and GIF (Pillow) video rendering backend. |
| `pv-diagram` | Software-engineering diagram nodes, animated `Arrow` connectors (`grow` + `packet`), routing, deterministic layouts, and builders. |
| `pv-focus` | Animated `Camera`, spotlight dimming, crisp screen-space captions, and declarative `Story` walkthroughs. |
| `pv-dsl` | Validated JSON scene loader, templates, and `paintvid` CLI. |

---

## Documentation & Demos

- **Interactive offline docs:** open [`web-docx/index.html`](web-docx/index.html) in any browser.
- **Markdown guides:** browse [`web-docx/docs/`](web-docx/docs/).
- **Curated samples:** see [`demo/`](demo/) (`01_login_sequence`, `02_data_pipeline`, `03_class_hierarchy`, `04_spotlight_story`).
- **JSON templates:** see [`templates/`](templates/) (`architecture.json`, `sequence.json`, `flipbook.json`, `walkthrough.json`).

---

## Local Development (`uv` workspace)

```bash
uv sync --all-packages
uv run pytest
uv run ruff check .
uv build --out-dir dist/paintvid
```

---

## Author

Developed by **Mayank Choudhary**

- PyPI: https://pypi.org/project/paintvid/
- GitHub: https://github.com/Mayank170906/pv-diagram
- LinkedIn: https://www.linkedin.com/in/mayank170906/
- Instagram: https://www.instagram.com/_roshan179/
