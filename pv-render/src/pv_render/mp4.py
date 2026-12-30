"""MP4 video writer using imageio + imageio-ffmpeg."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import numpy as np


def _frame_times(start: float, end: float, fps: float) -> list[float]:
    total = max(1, round((end - start) * fps))
    return [start + i / fps for i in range(total)]


def write_mp4(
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
    """Render *canvas* frames between *start* and *end* into an MP4 file."""
    try:
        import imageio.v2 as imageio
    except ImportError as exc:
        raise RuntimeError(
            "MP4 export requires 'imageio' and 'imageio-ffmpeg'. "
            "Install with: uv add --package pv-render imageio imageio-ffmpeg"
        ) from exc

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    eff_end = float(canvas.duration if end is None else end)
    eff_fps = float(canvas.fps if fps is None else fps)
    times = _frame_times(float(start), eff_end, eff_fps)

    try:
        writer = imageio.get_writer(
            str(out),
            fps=eff_fps,
            codec="libx264",
            quality=quality,
            macro_block_size=1,
            ffmpeg_log_level="error",
        )
    except Exception as exc:
        raise RuntimeError(
            "Failed to open ffmpeg writer. Ensure 'imageio-ffmpeg' is installed "
            "(uv add --package pv-render imageio-ffmpeg)."
        ) from exc

    total = len(times)
    try:
        for idx, t in enumerate(times, start=1):
            frame = canvas.render_frame(t).convert("RGB")
            writer.append_data(np.asarray(frame))
            if on_progress is not None:
                on_progress(idx, total)
            elif progress_every > 0 and (idx % progress_every == 0 or idx == total):
                print(f"[pv-render] MP4 {out.name}: frame {idx}/{total} (t={t:.2f}s)")
    finally:
        writer.close()

    return out
