"""GIF animation writer using Pillow."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

from PIL import Image as PILImage


def write_gif(
    canvas: Any,
    path: str | Path,
    *,
    start: float = 0.0,
    end: float | None = None,
    fps: float | None = None,
    progress_every: int = 30,
    on_progress: Callable[[int, int], None] | None = None,
) -> Path:
    """Render *canvas* frames between *start* and *end* into a looping GIF file."""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    eff_end = float(canvas.duration if end is None else end)
    eff_fps = float(canvas.fps if fps is None else fps)
    total = max(1, round((eff_end - float(start)) * eff_fps))
    duration_ms = max(10, round(1000.0 / eff_fps))

    frames: list[PILImage.Image] = []
    for idx in range(total):
        t = float(start) + idx / eff_fps
        frame = canvas.render_frame(t).convert("RGBA")
        frames.append(frame)
        step = idx + 1
        if on_progress is not None:
            on_progress(step, total)
        elif progress_every > 0 and (step % progress_every == 0 or step == total):
            print(f"[pv-render] GIF {out.name}: frame {step}/{total} (t={t:.2f}s)")

    frames[0].save(
        out,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        disposal=2,
    )
    return out
