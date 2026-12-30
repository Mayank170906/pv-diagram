"""Timeline and Shape animation extensions for paintvid."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from PIL import Image as PILImage
from pv_core.canvas import Canvas as CoreCanvas
from pv_core.color import parse_color
from pv_core.shapes import Shape

from pv_anim.easing import EasingFn
from pv_anim.keyframes import KeyframeTrack, normalize_keyframes


def _ensure_anim_meta(shape: Shape) -> dict[str, Any]:
    meta = getattr(shape, "_anim_meta", None)
    if meta is None:
        meta = {
            "tracks": {},
            "start": 0.0,
            "end": None,
        }
        shape._anim_meta = meta  # type: ignore[attr-defined]
    return meta


def shape_animate(
    self: Shape,
    prop: str,
    keyframes: Sequence[tuple[float, Any]],
    ease: str | EasingFn = "ease_in_out",
) -> Shape:
    meta = _ensure_anim_meta(self)
    meta["tracks"][prop] = normalize_keyframes(keyframes, ease=ease)
    return self


def shape_set(self: Shape, **props: Any) -> Shape:
    self.props.update(props)
    return self


def shape_show(self: Shape, start: float = 0.0, end: float | None = None) -> Shape:
    meta = _ensure_anim_meta(self)
    meta["start"] = float(start)
    meta["end"] = None if end is None else float(end)
    return self


def shape_visible_at(self: Shape, t: float) -> bool:
    meta = _ensure_anim_meta(self)
    start = float(meta["start"])
    end = meta["end"]
    return t >= start and (end is None or t <= float(end))


def shape_value_at(self: Shape, prop: str, t: float) -> Any:
    meta = _ensure_anim_meta(self)
    track: KeyframeTrack | None = meta["tracks"].get(prop)
    if track is not None:
        return track.value_at(t)
    return self.props.get(prop)


def shape_resolve(self: Shape, t: float) -> dict[str, Any]:
    resolved = dict(self.props)
    meta = _ensure_anim_meta(self)
    for prop, track in meta["tracks"].items():
        resolved[prop] = track.value_at(t)
    return resolved


def install() -> None:
    """Attach animation methods onto :class:`pv_core.shapes.Shape` (idempotent)."""
    if getattr(Shape, "_pv_anim_installed", False):
        return
    Shape.animate = shape_animate  # type: ignore[attr-defined]
    Shape.set = shape_set  # type: ignore[attr-defined]
    Shape.show = shape_show  # type: ignore[attr-defined]
    Shape.visible_at = shape_visible_at  # type: ignore[attr-defined]
    Shape.value_at = shape_value_at  # type: ignore[attr-defined]
    Shape.resolve = shape_resolve  # type: ignore[attr-defined]
    Shape._pv_anim_installed = True  # type: ignore[attr-defined]


class Canvas(CoreCanvas):
    """Animated canvas with ``fps``, ``duration``, and ``render_frame(t)``."""

    def __init__(
        self,
        width: int = 1280,
        height: int = 720,
        background: Any = "#0f172a",
        *,
        fps: float = 30.0,
        duration: float = 5.0,
    ) -> None:
        install()
        super().__init__(width=width, height=height, background=background)
        self.fps = float(fps)
        self.duration = float(duration)

    def render_frame(self, t: float | None = None) -> PILImage.Image:
        """Render all shapes visible at time *t* (defaults to ``0.0``)."""
        time_val = 0.0 if t is None else float(t)
        bg = parse_color(self.background) or (0, 0, 0, 0)
        img = PILImage.new("RGBA", (self.width, self.height), bg)
        for shape in sorted(self.shapes, key=lambda s: (s.z, s._insertion)):
            if not shape.visible_at(time_val):  # type: ignore[attr-defined]
                continue
            resolved = shape.resolve(time_val)  # type: ignore[attr-defined]
            # Allow dynamic shapes (like SpriteShape or Arrow) to inspect current time.
            resolved["_t"] = time_val
            shape.render(img, props=resolved)
        return img

    def save_frame(self, path: str, t: float | None = None) -> Any:
        from pathlib import Path

        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self.render_frame(t).save(out, format="PNG")
        return out


install()
