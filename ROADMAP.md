# paintvid Roadmap

## Phase 0 — Workspace Scaffold
- [x] `uv` workspace root (`pyproject.toml`, `.python-version`, `uv.lock`)
- [x] 7 workspace member packages with src-layout and strict `[tool.uv.sources]`
- [x] Root dev deps (`pytest`, `ruff`)
- [x] `Makefile`, root `README.md`, `ROADMAP.md`
- [x] Per-package `README.md` stubs and smoke + import-lint tests
- [x] `uv sync --all-packages`, `uv run pytest`, `uv run ruff check .`, and `uv build --package pv-core` verified

## Phase 1 — `pv-core`
- [x] `color.py` (`#hex`, `rgb()`, `rgba()`, named colors → RGBA)
- [x] `path.py` (`Path`: `move_to`, `line_to`, `quad_to`, `cubic_to`, `close`, `sample`)
- [x] `shapes.py` (`Rect`, `Circle`, `Ellipse`, `Polygon`, `Line`, `Text`, `Image`, `PathShape`)
- [x] `canvas.py` (`Canvas`, z-order, `render_frame`, `save_frame`)
- [x] Unit tests and `demos/core_poster.py`

## Phase 2 — `pv-anim`
- [x] `easing.py`
- [x] `keyframes.py`
- [x] `timeline.py`
- [x] Unit tests and `demos/anim_motion.py`

## Phase 3 — `pv-frames`
- [x] `AnimatedSprite` + image list, sheet slicing, procedural callback sources
- [x] Named clips + `play(name)`
- [x] `SpriteShape` wrapper
- [x] Unit tests and `demos/frames_flipbook.py`

## Phase 4 — `pv-render`  (Milestone: v0.1 COMPLETE)
- [x] `mp4.py` (`imageio` + `imageio-ffmpeg`)
- [x] `gif.py` (Pillow)
- [x] `Canvas.render(...)`
- [x] Unit tests and video demos

## Phase 5 — `pv-diagram`
- [x] Nodes (`ModuleNode`, `ClassNode`, `ServiceNode`, `DbNode`, `ActorNode`)
- [x] Connectors (`Arrow`, routing, `grow`, packet)
- [x] Deterministic layouts (`grid`, `column`, `row`, `tree`)
- [x] Builders (architecture, component, sequence, dataflow, class)
- [x] Unit tests and `demos/diagram_arch.py`

## Phase 6 — `pv-focus`  (Milestone: v0.2 COMPLETE)
- [x] `Camera` (`pan_to`, `zoom_to`, `follow`)
- [x] Spotlight (`highlight`, `dim`)
- [x] `Story` timeline expansion
- [x] Unit tests and `demos/story_arch.py`

## Phase 7 — `pv-dsl`  (Milestone: v0.3 COMPLETE)
- [x] Schema and `load_scene`
- [x] CLI (`python -m pv_dsl` and `paintvid` script entry point)
- [x] Templates (`architecture.json`, `sequence.json`, `flipbook.json`, `walkthrough.json`)
- [x] Tests and docs
