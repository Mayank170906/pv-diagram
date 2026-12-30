"""2D vector path builder sampled to polylines."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

Point = tuple[float, float]


@dataclass(frozen=True)
class _Command:
    kind: str
    args: tuple[Any, ...]


class Path:
    """Minimal Bezier-capable path supporting move, line, quad, cubic, and close."""

    def __init__(self) -> None:
        self._commands: list[_Command] = []
        self._closed: bool = False

    @property
    def is_closed(self) -> bool:
        return self._closed

    def move_to(self, x: float, y: float) -> Path:
        self._commands.append(_Command("M", (float(x), float(y))))
        return self

    def line_to(self, x: float, y: float) -> Path:
        self._commands.append(_Command("L", (float(x), float(y))))
        return self

    def quad_to(self, cx: float, cy: float, x: float, y: float) -> Path:
        self._commands.append(_Command("Q", (float(cx), float(cy), float(x), float(y))))
        return self

    def cubic_to(
        self,
        c1x: float,
        c1y: float,
        c2x: float,
        c2y: float,
        x: float,
        y: float,
    ) -> Path:
        self._commands.append(
            _Command(
                "C",
                (float(c1x), float(c1y), float(c2x), float(c2y), float(x), float(y)),
            )
        )
        return self

    def close(self) -> Path:
        self._commands.append(_Command("Z", ()))
        self._closed = True
        return self

    def sample(self, steps: int = 24) -> list[Point]:
        """Flatten path commands into a list of ``(x, y)`` points."""
        if steps < 1:
            raise ValueError("steps must be >= 1")

        pts: list[Point] = []
        cur: Point = (0.0, 0.0)
        start: Point = (0.0, 0.0)

        for cmd in self._commands:
            if cmd.kind == "M":
                x, y = cmd.args
                cur = (x, y)
                start = cur
                pts.append(cur)
            elif cmd.kind == "L":
                x, y = cmd.args
                cur = (x, y)
                pts.append(cur)
            elif cmd.kind == "Q":
                cx, cy, x, y = cmd.args
                x0, y0 = cur
                for i in range(1, steps + 1):
                    t = i / steps
                    mt = 1.0 - t
                    px = mt * mt * x0 + 2.0 * mt * t * cx + t * t * x
                    py = mt * mt * y0 + 2.0 * mt * t * cy + t * t * y
                    pts.append((px, py))
                cur = (x, y)
            elif cmd.kind == "C":
                c1x, c1y, c2x, c2y, x, y = cmd.args
                x0, y0 = cur
                for i in range(1, steps + 1):
                    t = i / steps
                    mt = 1.0 - t
                    px = (
                        mt * mt * mt * x0
                        + 3.0 * mt * mt * t * c1x
                        + 3.0 * mt * t * t * c2x
                        + t * t * t * x
                    )
                    py = (
                        mt * mt * mt * y0
                        + 3.0 * mt * mt * t * c1y
                        + 3.0 * mt * t * t * c2y
                        + t * t * t * y
                    )
                    pts.append((px, py))
                cur = (x, y)
            elif cmd.kind == "Z":
                if pts and cur != start:
                    pts.append(start)
                cur = start

        return pts
