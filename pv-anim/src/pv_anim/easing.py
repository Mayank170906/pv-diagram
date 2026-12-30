"""Easing functions mapping normalized progress u in [0, 1] -> [0, 1]."""

from __future__ import annotations

from collections.abc import Callable

EasingFn = Callable[[float], float]


def _clamp(u: float) -> float:
    return max(0.0, min(1.0, float(u)))


def linear(u: float) -> float:
    return _clamp(u)


def ease_in(u: float) -> float:
    x = _clamp(u)
    return x * x


def ease_out(u: float) -> float:
    x = _clamp(u)
    return 1.0 - (1.0 - x) * (1.0 - x)


def ease_in_out(u: float) -> float:
    x = _clamp(u)
    if x < 0.5:
        return 2.0 * x * x
    return 1.0 - ((-2.0 * x + 2.0) ** 2) / 2.0


def ease_in_cubic(u: float) -> float:
    x = _clamp(u)
    return x * x * x


def ease_out_cubic(u: float) -> float:
    x = _clamp(u)
    return 1.0 - (1.0 - x) ** 3


def hold(u: float) -> float:
    return 1.0 if float(u) >= 1.0 else 0.0


EASINGS: dict[str, EasingFn] = {
    "linear": linear,
    "ease_in": ease_in,
    "ease_out": ease_out,
    "ease_in_out": ease_in_out,
    "ease_in_cubic": ease_in_cubic,
    "ease_out_cubic": ease_out_cubic,
    "hold": hold,
}


def get_easing(ease: str | EasingFn | None) -> EasingFn:
    """Resolve an easing name or callable into an easing function."""
    if ease is None:
        return linear
    if callable(ease):
        return ease
    key = ease.strip().lower()
    if key not in EASINGS:
        raise ValueError(f"Unknown easing {ease!r}. Valid options: {sorted(EASINGS)}")
    return EASINGS[key]
