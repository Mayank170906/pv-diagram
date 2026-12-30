"""CLI entry point: python -m pv_dsl <scene.json> <out.mp4|gif|png>."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from pv_dsl.loader import load_scene


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="paintvid",
        description="Render a declarative paintvid JSON scene to MP4, GIF, or PNG.",
    )
    parser.add_argument("scene", help="Path to scene JSON file.")
    parser.add_argument("output", help="Output path (.mp4, .gif, or .png).")
    parser.add_argument("--fps", type=float, default=None, help="Override scene FPS.")
    parser.add_argument("--start", type=float, default=0.0, help="Start time in seconds.")
    parser.add_argument("--end", type=float, default=None, help="End time in seconds.")
    args = parser.parse_args(argv)

    canvas = load_scene(args.scene)
    out = canvas.render(args.output, start=args.start, end=args.end, fps=args.fps)  # type: ignore[attr-defined]
    print(f"Rendered {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
