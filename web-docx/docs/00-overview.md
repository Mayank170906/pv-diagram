# paintvid — Overview & Architecture

`paintvid` is a **structured, script-driven Python video generator** designed for clean motion graphics and animated software-engineering diagrams. It is built as a strict, bottom-up **`uv` workspace** of 7 installable packages.

## Design Philosophy

- **Bottom-up, layered architecture**: Each package only imports packages below it in the dependency graph (enforced automatically by `tests/test_import_lint.py`).
- **Minimal & Godot-inspired**: Frames, keyframes, sprites, and camera are plain data — no scene tree, no editor, no ECS, no physics engine.
- **API before DSL**: Every feature is a tested Python API first; `pv-dsl` is a thin JSON builder on top.
- **Offscreen RGBA layers**: Shapes render onto tight offscreen RGBA layers before compositing, making opacity, scale, rotation, and camera transforms consistent.

## Dependency Graph

```text
pv-core                     (pillow)
 ├── pv-anim                (pv-core)
 ├── pv-frames              (pv-core)
 ├── pv-render              (pv-core, pv-anim, pv-frames, numpy, imageio, imageio-ffmpeg)
 └── pv-diagram             (pv-core, pv-anim)
       └── pv-focus         (pv-diagram, pv-anim)
             └── pv-dsl     (all 6 packages)
```

## Quick Start

```bash
# 1. Sync all 7 workspace members + dev tools into one shared .venv
uv sync --all-packages

# 2. Run the full test suite (35 tests)
uv run pytest

# 3. Lint
uv run ruff check .

# 4. Render a JSON template directly to MP4
uv run python -m pv_dsl templates/architecture.json demos/out/dsl_arch.mp4
```

## Repository Structure

| Path | Description |
|---|---|
| `pv-core/` | Static drawing foundation (no time/motion). |
| `pv-anim/` | Easing curves, keyframe tracks, visibility windows, timeline `Canvas`. |
| `pv-frames/` | Godot-style frame-sequence sprites, sprite-sheet slicing, procedural flipbooks. |
| `pv-render/` | MP4 (`libx264` via `imageio-ffmpeg`) and GIF (Pillow) video writers. |
| `pv-diagram/` | Architecture/sequence/class/component/dataflow nodes, animated arrows, deterministic layouts. |
| `pv-focus/` | Animated camera transform, spotlight dimming, screen-space captions, `Story`. |
| `pv-dsl/` | Validated JSON scene loader and `paintvid` CLI. |
| `demos/` | One runnable demo script per package writing to `demos/out/`. |
| `templates/` | Ready-to-render JSON templates (`architecture`, `sequence`, `flipbook`, `walkthrough`). |
| `assets/` | Shared sample PNG badge and 4×2 sprite strip. |
| `tests/` | Repo-wide import-lint test enforcing the dependency graph. |
| `web-docx/` | This documentation site and Markdown reference. |
