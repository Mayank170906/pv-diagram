"""Sample 2: Animated real-time data pipeline with packets and bezier connectors."""

from pathlib import Path

import pv_render  # noqa: F401 - attaches Canvas.render
from pv_anim import Canvas
from pv_core import Text
from pv_diagram import Arrow, DbNode, ModuleNode, ServiceNode

OUT_DIR = Path(__file__).resolve().parent / "output"


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    canvas = Canvas(1280, 720, background="#0f172a", fps=24, duration=4.5)
    canvas.add(Text("Real-Time Data Pipeline", 640, 56, size=36, color="#f8fafc", anchor="ma"))

    ingest = ModuleNode("Event Ingest", subtitle="HTTP / Webhooks", x=80, y=300, w=200, h=96)
    stream = ServiceNode("Kafka Cluster", subtitle="Topics & Partitions", x=370, y=180, w=210, h=96)
    worker = ServiceNode("Stream Worker", subtitle="Aggregate / Enrich", x=370, y=420, w=210, h=96)
    lake = DbNode("Data Warehouse", subtitle="Parquet / SQL", x=700, y=300, w=220, h=110)
    dash = ModuleNode("Live Dashboard", subtitle="Charts & Alerts", x=1010, y=300, w=200, h=96)

    for node in (ingest, stream, worker, lake, dash):
        canvas.add(node)

    arrows = [
        Arrow(ingest, "E", stream, "W", route="bezier", label="raw events", stroke="#38bdf8")
        .grow(0.2, 1.0)
        .packet(1.0, 2.0, color="#facc15", radius=7),
        Arrow(stream, "S", worker, "N", route="straight", label="consume", stroke="#10b981")
        .grow(1.1, 1.9)
        .packet(1.9, 2.8, color="#34d399", radius=7),
        Arrow(worker, "E", lake, "W", route="bezier", label="batch write", stroke="#f59e0b")
        .grow(2.0, 2.9)
        .packet(2.9, 3.6, color="#fbbf24", radius=7),
        Arrow(stream, "E", lake, "W", route="bezier", style="dotted", stroke="#a78bfa")
        .grow(1.6, 2.8),
        Arrow(lake, "E", dash, "W", route="straight", label="query", stroke="#38bdf8")
        .grow(3.0, 3.8)
        .packet(3.8, 4.4, color="#f8fafc", radius=7),
    ]
    for arr in arrows:
        canvas.add(arr)

    mp4 = canvas.render(OUT_DIR / "02_data_pipeline.mp4")
    gif = canvas.render(OUT_DIR / "02_data_pipeline.gif", fps=12)
    print(f"Saved {mp4} and {gif}")


if __name__ == "__main__":
    main()
