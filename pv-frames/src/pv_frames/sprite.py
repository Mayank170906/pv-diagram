"""Minimal Godot-style frame-sequence animation for paintvid."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from pathlib import Path as FilePath
from typing import Any

from PIL import Image as PILImage
from PIL import ImageDraw
from pv_core.shapes import Bounds, Shape


def _to_rgba_image(item: str | FilePath | PILImage.Image) -> PILImage.Image:
    if isinstance(item, PILImage.Image):
        return item.convert("RGBA")
    with PILImage.open(item) as im:
        return im.convert("RGBA")


class AnimatedSprite:
    """Frame-sequence sprite supporting looping, play-once, and named clips."""

    def __init__(
        self,
        frames: Sequence[PILImage.Image],
        fps: float = 12.0,
        loop: bool = True,
        *,
        clips: Mapping[str, AnimatedSprite | Sequence[PILImage.Image]] | None = None,
    ) -> None:
        if not frames:
            raise ValueError("AnimatedSprite requires at least one frame")
        self.frames: list[PILImage.Image] = [f.convert("RGBA") for f in frames]
        self.fps: float = float(fps)
        self.loop: bool = bool(loop)
        self._elapsed: float = 0.0
        self._frame_index: int = 0
        self._finished: bool = False
        self.clips: dict[str, tuple[list[PILImage.Image], float, bool]] = {}
        self.current_clip: str | None = None

        if clips:
            for name, spec in clips.items():
                if isinstance(spec, AnimatedSprite):
                    self.clips[name] = (list(spec.frames), spec.fps, spec.loop)
                else:
                    self.clips[name] = ([f.convert("RGBA") for f in spec], self.fps, self.loop)

    @property
    def frame_index(self) -> int:
        return self._frame_index

    @property
    def finished(self) -> bool:
        return self._finished

    @property
    def image(self) -> PILImage.Image:
        return self.frames[self._frame_index]

    def reset(self) -> None:
        self._elapsed = 0.0
        self._frame_index = 0
        self._finished = False

    def index_at(self, t: float) -> int:
        """Compute frame index for timestamp *t* (seconds)."""
        if t <= 0.0 or len(self.frames) == 1 or self.fps <= 0.0:
            return 0
        raw = int(t * self.fps)
        if self.loop:
            return raw % len(self.frames)
        return min(raw, len(self.frames) - 1)

    def frame_at(self, t: float) -> PILImage.Image:
        return self.frames[self.index_at(t)]

    def update(self, dt: float) -> PILImage.Image:
        """Advance playback by *dt* seconds and return the current frame image."""
        if dt > 0.0 and not self._finished:
            self._elapsed += float(dt)
            raw = int(self._elapsed * self.fps) if self.fps > 0.0 else 0
            if self.loop:
                self._frame_index = raw % len(self.frames)
            elif raw >= len(self.frames) - 1:
                self._frame_index = len(self.frames) - 1
                self._finished = True
            else:
                self._frame_index = raw
        return self.image

    def play(self, name: str) -> AnimatedSprite:
        """Switch to a named clip and reset playback."""
        if name not in self.clips:
            raise KeyError(f"Unknown clip {name!r}. Available: {sorted(self.clips)}")
        frames, fps, loop = self.clips[name]
        self.frames = list(frames)
        self.fps = fps
        self.loop = loop
        self.current_clip = name
        self.reset()
        return self

    @classmethod
    def from_images(
        cls,
        sources: Sequence[str | FilePath | PILImage.Image],
        fps: float = 12.0,
        loop: bool = True,
    ) -> AnimatedSprite:
        return cls([_to_rgba_image(s) for s in sources], fps=fps, loop=loop)

    @classmethod
    def from_sheet(
        cls,
        source: str | FilePath | PILImage.Image,
        rows: int,
        cols: int,
        fps: float = 12.0,
        loop: bool = True,
    ) -> AnimatedSprite:
        """Slice a grid sprite sheet left-to-right, top-to-bottom."""
        if rows < 1 or cols < 1:
            raise ValueError("rows and cols must be >= 1")
        sheet = _to_rgba_image(source)
        cell_w = sheet.width // cols
        cell_h = sheet.height // rows
        if cell_w < 1 or cell_h < 1:
            raise ValueError("Sprite sheet dimensions too small for requested grid")
        frames: list[PILImage.Image] = []
        for r in range(rows):
            for c in range(cols):
                box = (c * cell_w, r * cell_h, (c + 1) * cell_w, (r + 1) * cell_h)
                frames.append(sheet.crop(box))
        return cls(frames, fps=fps, loop=loop)

    @classmethod
    def from_callback(
        cls,
        draw_frame_fn: Callable[[int], PILImage.Image],
        n: int,
        fps: float = 12.0,
        loop: bool = True,
    ) -> AnimatedSprite:
        """Build frames procedurally by calling ``draw_frame_fn(i)`` for ``i in range(n)``."""
        if n < 1:
            raise ValueError("n must be >= 1")
        return cls([draw_frame_fn(i).convert("RGBA") for i in range(n)], fps=fps, loop=loop)


class SpriteShape(Shape):
    """Shape wrapper around an :class:`AnimatedSprite` for timeline rendering."""

    def __init__(
        self,
        sprite: AnimatedSprite,
        x: float,
        y: float,
        w: float | None = None,
        h: float | None = None,
        *,
        start: float = 0.0,
        opacity: float = 1.0,
        scale: float = 1.0,
        rotation: float = 0.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        self.sprite = sprite
        sw, sh = sprite.image.size
        super().__init__(
            z=z,
            x=x,
            y=y,
            w=float(sw if w is None else w),
            h=float(sh if h is None else h),
            sprite_start=float(start),
            opacity=opacity,
            scale=scale,
            rotation=rotation,
            **extra,
        )

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        x, y, w, h = float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"])
        return (x, y, x + w, y + h)

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        t = float(p.get("_t", 0.0)) - float(p.get("sprite_start", 0.0))
        frame = self.sprite.frame_at(max(0.0, t))
        w = max(1, round(float(p["w"])))
        h = max(1, round(float(p["h"])))
        if frame.size != (w, h):
            frame = frame.resize((w, h), PILImage.Resampling.NEAREST)
        layer.alpha_composite(frame, (round(float(p["x"]) - ox), round(float(p["y"]) - oy)))
