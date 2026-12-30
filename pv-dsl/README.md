# pv-dsl

Declarative JSON scene loader and CLI for `paintvid`.

## Public API

| Symbol | Purpose |
|---|---|
| `load_scene(dict_or_path)` | Validate and build a `pv_anim.Canvas` from a dict or JSON file. |
| `SceneValidationError` | `ValueError` subclass with located JSON path (`scene.shapes[0]...`). |
| `python -m pv_dsl <scene.json> <out.mp4\|gif\|png>` | CLI entry point (also exposed as `paintvid`). |

## Schema Summary

```json
{
  "canvas": { "width": 1280, "height": 720, "background": "#0f172a", "fps": 30, "duration": 5.0 },
  "shapes": [
    { "type": "rect", "x": 40, "y": 40, "w": 120, "h": 80, "fill": "#38bdf8",
      "show": [0, 4], "animate": { "x": { "keyframes": [[0, 40], [2, 400]], "ease": "linear" } } }
  ],
  "sprites": [
    { "source": "sheet", "path": "assets/sprite_strip.png", "rows": 2, "cols": 4, "fps": 8, "x": 100, "y": 100 }
  ],
  "diagram": {
    "type": "architecture",
    "nodes": [{ "id": "api", "type": "module", "label": "API" }],
    "edges": [{ "id": "e1", "from": "api", "to": "db", "grow": [0.5, 1.5], "packet": [1.5, 2.5] }]
  },
  "story": [
    { "action": "step", "focus": "api", "note": "Request arrives", "dur": 1.5, "zoom": true },
    { "action": "link", "edge": "e1", "grow": 1.0, "packet": true },
    { "action": "zoom", "target": "reset", "dur": 0.7 },
    { "action": "caption", "text": "Done", "dur": 1.0 }
  ]
}
```

## Example (JSON → MP4)

```bash
uv run python -m pv_dsl templates/architecture.json demos/out/dsl_arch.mp4
```

Templates included in `templates/`: `architecture.json`, `sequence.json`, `flipbook.json`, `walkthrough.json`.
