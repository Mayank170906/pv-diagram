"""Spotlight dimming helpers operating on shape opacity keyframes."""

from __future__ import annotations

from collections.abc import Iterable
from typing import Any

from pv_anim import Canvas


def dim(
    shape: Any,
    start: float,
    dur: float,
    *,
    level: float = 0.35,
    fade: float = 0.25,
) -> Any:
    """Animate *shape* opacity down to *level* for *dur* seconds, then back to 1.0."""
    s = float(start)
    end = s + max(0.0, float(dur))
    f = min(float(fade), max(0.01, float(dur) / 3.0))
    base_op = float(shape.props.get("opacity", 1.0))

    meta = getattr(shape, "_anim_meta", None)
    existing = meta["tracks"].get("opacity").keyframes if meta and "opacity" in meta["tracks"] else []
    kfs: list[tuple[float, float]] = list(existing) if existing else [(0.0, base_op)]
    kfs.extend([(s, base_op), (s + f, float(level)), (max(s + f, end - f), float(level)), (end, base_op)])
    shape.animate("opacity", kfs, ease="ease_in_out")
    return shape


def highlight(
    canvas: Canvas,
    targets: Any | Iterable[Any],
    start: float,
    dur: float,
    *,
    dim_others: bool = True,
    dim_level: float = 0.32,
    fade: float = 0.25,
) -> None:
    """Highlight *targets* by optionally dimming all other non-caption shapes."""
    if not dim_others:
        return
    if isinstance(targets, (list, tuple, set)):
        focused = set(targets)
    else:
        focused = {targets}

    for shape in canvas.shapes:
        if shape in focused or shape.props.get("_is_caption", False):
            continue
        dim(shape, start, dur, level=dim_level, fade=fade)
