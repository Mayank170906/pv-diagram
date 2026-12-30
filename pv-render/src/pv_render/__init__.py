"""pv-render: MP4 and GIF video rendering backend for paintvid."""

from pv_render.gif import write_gif
from pv_render.mp4 import write_mp4
from pv_render.renderer import install, render

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "install",
    "render",
    "write_gif",
    "write_mp4",
]
