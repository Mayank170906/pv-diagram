# `pv-dsl` — JSON Scene Loader & CLI

**Dependencies:** all 6 packages (`pv-core`, `pv-anim`, `pv-frames`, `pv-render`, `pv-diagram`, `pv-focus`)  
**Import:** `from pv_dsl import load_scene, SceneValidationError`

`pv-dsl` lets humans or AI agents describe an entire video, animated diagram, or narrated walkthrough in a single JSON file and render it with one command.

## CLI Usage

```bash
# Module invocation
uv run python -m pv_dsl templates/architecture.json demos/out/dsl_arch.mp4

# Installed console script
uv run paintvid templates/walkthrough.json out.mp4

# Override timing / FPS
uv run python -m pv_dsl templates/flipbook.json out.gif --fps 12 --start 0 --end 1.5
```

## Scene Schema

| Top-level key | Type | Purpose |
|---|---|---|
| `canvas` | object | `width`, `height`, `background`, `fps`, `duration`. |
| `shapes` | array | Any `pv-core` shape (`rect`, `circle`, `ellipse`, `polygon`, `line`, `text`, `image`, `path`) + optional `z`, `show`, `animate`. |
| `sprites` | array | `pv-frames` sprites (`source: "sheet"` or `"images"`). |
| `diagram` | object | `type` (`architecture`, `component`, `sequence`, `dataflow`, `class`), `title`, `nodes`/`actors`, `edges`/`messages`. |
| `story` | array | `pv-focus` steps: `step`, `link`, `zoom`, `caption`. |

### Error Handling

Invalid scenes raise `SceneValidationError` (subclass of `ValueError`) with an exact path location, e.g.:
- `scene.shapes[0]: missing required field 'type'`
- `scene.diagram.type: unknown diagram type 'invalid_diagram'`
- `scene.story[0].focus: unknown node id 'missing_id'`

## Included Templates (`templates/`)

| File | Description |
|---|---|
| `templates/architecture.json` | 3-node architecture with sequential growing arrows and packets. |
| `templates/sequence.json` | 3-actor request/response sequence diagram with lifelines. |
| `templates/flipbook.json` | 4×2 sprite sheet animation. |
| `templates/walkthrough.json` | Full narrated walkthrough with camera zoom, spotlight, links, and captions. |
