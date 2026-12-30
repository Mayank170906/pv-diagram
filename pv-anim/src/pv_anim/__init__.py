"""pv-anim: keyframes, easing curves, and time-based timeline for paintvid."""

from pv_anim.easing import (
    EASINGS,
    ease_in,
    ease_in_cubic,
    ease_in_out,
    ease_out,
    ease_out_cubic,
    get_easing,
    hold,
    linear,
)
from pv_anim.keyframes import KeyframeTrack, interpolate, normalize_keyframes
from pv_anim.timeline import Canvas, install

__version__ = "0.1.0"

__all__ = [
    "EASINGS",
    "Canvas",
    "KeyframeTrack",
    "__version__",
    "ease_in",
    "ease_in_cubic",
    "ease_in_out",
    "ease_out",
    "ease_out_cubic",
    "get_easing",
    "hold",
    "install",
    "interpolate",
    "linear",
    "normalize_keyframes",
]
