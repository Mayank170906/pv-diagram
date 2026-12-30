"""pv-focus: camera, spotlight dimming, and story walkthroughs for paintvid."""

from pv_focus.camera import Camera
from pv_focus.spotlight import dim, highlight
from pv_focus.story import Story

__version__ = "0.1.0"

__all__ = [
    "Camera",
    "Story",
    "__version__",
    "dim",
    "highlight",
]
