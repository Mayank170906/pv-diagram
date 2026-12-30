"""Static Canvas renderer for paintvid."""

from __future__ import annotations

from pathlib import Path as FilePath
from typing import Any

from PIL import Image as PILImage

from pv_core.color import parse_color
from pv_core.shapes import Shape


class Canvas:
    """2D RGBA canvas holding shapes ordered by ``(z, insertion_order)``."""

    def __init__(
        self,
        width: int = 1280,
        height: int = 720,
        background: Any = "#0f172a",
    ) -> None:
        self.width = int(width)
        self.height = int(height)
        self.background = background
        self.shapes: list[Shape] = []
        self._next_insertion = 0

    def add(self, shape: Shape, z: int | None = None) -> Shape:
        """Add *shape* to the canvas, optionally overriding its z-order."""
        if z is not None:
            shape.z = int(z)
        shape._insertion = self._next_insertion
        self._next_insertion += 1
        self.shapes.append(shape)
        return shape

    def render_frame(self) -> PILImage.Image:
        """Render all shapes in z-order onto a fresh RGBA image."""
        bg = parse_color(self.background) or (0, 0, 0, 0)
        img = PILImage.new("RGBA", (self.width, self.height), bg)
        for shape in sorted(self.shapes, key=lambda s: (s.z, s._insertion)):
            shape.render(img)
        return img

    def save_frame(self, path: str | FilePath) -> FilePath:
        """Render a frame and save it to *path* as PNG."""
        out = FilePath(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        self.render_frame().save(out, format="PNG")
        return out
