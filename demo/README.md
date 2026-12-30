# demo/ — Curated `paintvid` Samples

Runnable showcase scripts and their generated outputs under `demo/output/`.

| Script | Outputs | Demonstrates |
|---|---|---|
| `01_login_sequence.py` | `01_login_sequence.png`, `01_login_sequence.mp4` | Sequence diagram with Actor, Module, Service, DB, lifelines, dotted replies. |
| `02_data_pipeline.py` | `02_data_pipeline.mp4`, `02_data_pipeline.gif` | Data-flow graph with bezier curves, dotted edge, and moving packets. |
| `03_class_hierarchy.py` | `03_class_hierarchy.png` | Deterministic `tree()` layout with `ClassNode`s and elbow connectors. |
| `04_spotlight_story.py` | `04_spotlight_story.mp4` | `pv-focus` `Story` with camera zoom, spotlight dimming, and captions. |

## Run all samples

```bash
uv run python demo/01_login_sequence.py
uv run python demo/02_data_pipeline.py
uv run python demo/03_class_hierarchy.py
uv run python demo/04_spotlight_story.py
```
