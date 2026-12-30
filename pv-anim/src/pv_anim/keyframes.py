"""Keyframe storage and value interpolation for pv-anim."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from pv_core.color import parse_color

from pv_anim.easing import EasingFn, get_easing


def _is_color_string(val: Any) -> bool:
    if not isinstance(val, str):
        return False
    try:
        parse_color(val)
        return True
    except (ValueError, TypeError):
        return False


def _lerp_num(a: float, b: float, u: float) -> float:
    return float(a) + (float(b) - float(a)) * u


def interpolate(a: Any, b: Any, u: float) -> Any:
    """Interpolate between *a* and *b* at eased progress *u* in ``[0, 1]``."""
    if u <= 0.0:
        return a
    if u >= 1.0:
        return b

    if isinstance(a, bool) or isinstance(b, bool):
        return a

    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return _lerp_num(a, b, u)

    if isinstance(a, str) and isinstance(b, str) and _is_color_string(a) and _is_color_string(b):
        ca = parse_color(a)
        cb = parse_color(b)
        if ca is not None and cb is not None:
            return tuple(round(_lerp_num(x, y, u)) for x, y in zip(ca, cb, strict=True))

    if (
        isinstance(a, (tuple, list))
        and isinstance(b, (tuple, list))
        and len(a) == len(b)
        and all(isinstance(x, (int, float)) and not isinstance(x, bool) for x in a)
        and all(isinstance(y, (int, float)) and not isinstance(y, bool) for y in b)
    ):
        vals = tuple(_lerp_num(x, y, u) for x, y in zip(a, b, strict=True))
        return list(vals) if isinstance(a, list) else vals

    return a


@dataclass
class KeyframeTrack:
    """Sorted list of ``(time, value)`` keyframes with an easing function."""

    keyframes: list[tuple[float, Any]] = field(default_factory=list)
    ease: EasingFn = field(default_factory=lambda: get_easing("ease_in_out"))

    def __post_init__(self) -> None:
        self.keyframes = sorted(((float(t), v) for t, v in self.keyframes), key=lambda kv: kv[0])

    def value_at(self, t: float) -> Any:
        if not self.keyframes:
            return None
        if t <= self.keyframes[0][0]:
            return self.keyframes[0][1]
        if t >= self.keyframes[-1][0]:
            return self.keyframes[-1][1]

        for (t0, v0), (t1, v1) in zip(self.keyframes, self.keyframes[1:], strict=False):
            if t0 <= t <= t1:
                span = t1 - t0
                if span <= 0.0:
                    return v1
                u = self.ease((t - t0) / span)
                return interpolate(v0, v1, u)

        return self.keyframes[-1][1]


def normalize_keyframes(
    keyframes: Sequence[tuple[float, Any]],
    ease: str | EasingFn = "ease_in_out",
) -> KeyframeTrack:
    """Create a :class:`KeyframeTrack` from a sequence of ``(t, val)`` tuples."""
    if not keyframes:
        raise ValueError("keyframes must contain at least one (t, value) pair")
    return KeyframeTrack(list(keyframes), get_easing(ease))
