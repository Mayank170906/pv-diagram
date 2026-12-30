"""High-level render dispatcher and Canvas.render integration."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from pv_anim import Canvas as AnimCanvas

from pv_render.gif import write_gif
from pv_render.mp4 import write_mp4


def render(
    canvas: Any,
    path: str | Path,
    *,
    start: float = 0.0,
    end: float | None = None,
    fps: float | None = None,
    quality: int = 8,
    progress_every: int = 30,
    on_progress: Callable[[int, int], None] | None = None,
) -> Path:
    """Render *canvas* to MP4, GIF, or PNG based on output file extension."""
    out = Path(path)
    ext = out.suffix.lower()
    if ext == ".gif":
        return write_gif(
            canvas,
            out,
            start=start,
            end=end,
            fps=fps,
            progress_every=progress_every,
            on_progress=on_progress,
        )
    if ext in {".mp4", ".mov", ".mkv", ".webm"}:
        return write_mp4(
            canvas,
            out,
            start=start,
            end=end,
            fps=fps,
            quality=quality,
            progress_every=progress_every,
            on_progress=on_progress,
        )
    if ext == ".png":
        out.parent.mkdir(parents=True, exist_ok=True)
        canvas.render_frame(start).save(out, format="PNG")
        return out
    raise ValueError(f"Unsupported output extension {ext!r}. Use .mp4, .gif, or .png.")


def install() -> None:
    """Attach ``.render(...)`` onto :class:`pv_anim.Canvas` (idempotent)."""
    if getattr(AnimCanvas, "_pv_render_installed", False):
        return

    def _canvas_render(
        self: AnimCanvas,
        path: str | Path,
        *,
        start: float = 0.0,
        end: float | None = None,
        fps: float | None = None,
        quality: int = 8,
        progress_every: int = 30,
        on_progress: Callable[[int, int], None] | None = None,
    ) -> Path:
        return render(
            self,
            path,
            start=start,
            end=end,
            fps=fps,
            quality=quality,
            progress_every=progress_every,
            on_progress=on_progress,
        )

    AnimCanvas.render = _canvas_render  # type: ignore[attr-defined]
    AnimCanvas._pv_render_installed = True  # type: ignore[attr-defined]


install()
