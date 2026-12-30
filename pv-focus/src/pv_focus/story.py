"""Declarative Story builder expanding walkthrough steps onto a timeline."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pv_anim import Canvas
from pv_diagram import Arrow, DiagramNode

from pv_focus.camera import Camera
from pv_focus.spotlight import highlight


@dataclass
class _StoryEvent:
    kind: str
    payload: dict[str, Any]


class Story:
    """Declarative narration timeline combining camera, spotlight, arrows, and captions."""

    def __init__(self, canvas: Canvas, camera: Camera | None = None) -> None:
        self.canvas = canvas
        self.camera = camera or Camera(canvas)
        self._events: list[_StoryEvent] = []
        self._built: bool = False
        self.duration: float = 0.0

    def step(
        self,
        *,
        focus: DiagramNode | None = None,
        note: str | None = None,
        dur: float = 1.6,
        zoom: bool = True,
        dim_others: bool = True,
        dim: float = 0.32,
    ) -> Story:
        self._events.append(
            _StoryEvent(
                "step",
                {
                    "focus": focus,
                    "note": note,
                    "dur": float(dur),
                    "zoom": bool(zoom),
                    "dim_others": bool(dim_others),
                    "dim": float(dim),
                },
            )
        )
        return self

    def link(
        self,
        a: Arrow | DiagramNode,
        b: DiagramNode | None = None,
        *,
        grow: float = 1.0,
        packet: bool = False,
        label: str | None = None,
        stroke: str = "#38bdf8",
    ) -> Story:
        self._events.append(
            _StoryEvent(
                "link",
                {
                    "a": a,
                    "b": b,
                    "grow": float(grow),
                    "packet": bool(packet),
                    "label": label,
                    "stroke": stroke,
                },
            )
        )
        return self

    def zoom(
        self,
        target: DiagramNode | tuple[float, ...] | None,
        *,
        dur: float = 1.0,
        zoom_level: float | None = None,
    ) -> Story:
        self._events.append(
            _StoryEvent("zoom", {"target": target, "dur": float(dur), "zoom": zoom_level})
        )
        return self

    def caption(self, text: str, *, dur: float = 1.5) -> Story:
        self._events.append(_StoryEvent("caption", {"text": str(text), "dur": float(dur)}))
        return self

    def build(self) -> float:
        """Expand all story events into keyframes, reveals, and captions."""
        t = 0.0
        for ev in self._events:
            p = ev.payload
            if ev.kind == "step":
                dur = p["dur"]
                focus = p["focus"]
                if focus is not None:
                    if p["zoom"]:
                        self.camera.zoom_to(focus, min(0.8, dur * 0.5), start=t)
                    if p["dim_others"]:
                        highlight(self.canvas, focus, t, dur, dim_level=p["dim"])
                if p["note"]:
                    self.camera.add_caption(p["note"], t, t + dur)
                t += dur
            elif ev.kind == "link":
                dur = p["grow"]
                obj = p["a"]
                if isinstance(obj, Arrow):
                    arrow = obj
                else:
                    if p["b"] is None:
                        raise ValueError("story.link(a, b) requires node b when a is a DiagramNode")
                    arrow = Arrow(obj, "E", p["b"], "W", label=p["label"], stroke=p["stroke"])
                    self.canvas.add(arrow)
                arrow.grow(t, t + dur)
                if p["packet"]:
                    arrow.packet(t + dur * 0.25, t + dur * 1.1)
                t += dur
            elif ev.kind == "zoom":
                dur = p["dur"]
                self.camera.zoom_to(p["target"], dur, start=t, zoom=p["zoom"])
                t += dur
            elif ev.kind == "caption":
                dur = p["dur"]
                self.camera.add_caption(p["text"], t, t + dur)
                t += dur

        self.duration = t
        self.canvas.duration = max(self.canvas.duration, t)
        self._built = True
        return t

    def play(self, out_path: str | Path, **kwargs: Any) -> Path:
        """Build the story (if not already built) and render via ``canvas.render``."""
        if not self._built:
            self.build()
        return self.canvas.render(out_path, **kwargs)  # type: ignore[attr-defined]
