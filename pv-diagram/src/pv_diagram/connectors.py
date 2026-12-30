"""Animated connectors (Arrow) with routing, progressive grow, and packet dots."""

from __future__ import annotations

import itertools
import math
from typing import Any

from PIL import Image as PILImage
from PIL import ImageDraw
from pv_anim.easing import get_easing
from pv_core.color import parse_color
from pv_core.path import Path as VectorPath
from pv_core.shapes import Bounds, Shape, load_font

from pv_diagram.nodes import DiagramNode

Point = tuple[float, float]


def polyline_arc_lengths(pts: list[Point]) -> list[float]:
    """Return cumulative arc lengths for a polyline."""
    if not pts:
        return []
    lengths = [0.0]
    total = 0.0
    for (x0, y0), (x1, y1) in itertools.pairwise(pts):
        total += math.hypot(x1 - x0, y1 - y0)
        lengths.append(total)
    return lengths


def slice_polyline(pts: list[Point], fraction: float) -> list[Point]:
    """Slice *pts* up to *fraction* in ``[0, 1]`` of cumulative arc length."""
    if not pts or fraction <= 0.0:
        return []
    if fraction >= 1.0 or len(pts) == 1:
        return list(pts)

    cum = polyline_arc_lengths(pts)
    target = cum[-1] * fraction
    if target <= 0.0:
        return [pts[0]]

    out: list[Point] = [pts[0]]
    for i in range(1, len(pts)):
        if cum[i] <= target:
            out.append(pts[i])
            if cum[i] == target:
                break
        else:
            seg = cum[i] - cum[i - 1]
            u = 0.0 if seg <= 0.0 else (target - cum[i - 1]) / seg
            x0, y0 = pts[i - 1]
            x1, y1 = pts[i]
            out.append((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u))
            break
    return out


def point_at_fraction(pts: list[Point], fraction: float) -> Point:
    """Return the interpolated ``(x, y)`` point at *fraction* along *pts*."""
    if not pts:
        return (0.0, 0.0)
    sliced = slice_polyline(pts, max(0.0, min(1.0, fraction)))
    return sliced[-1] if sliced else pts[0]


def _route_points(p0: Point, p1: Point, route: str) -> list[Point]:
    x0, y0 = p0
    x1, y1 = p1
    mode = route.strip().lower()
    if mode == "elbow":
        mx = (x0 + x1) / 2.0
        return [(x0, y0), (mx, y0), (mx, y1), (x1, y1)]
    if mode == "bezier":
        dx = max(40.0, abs(x1 - x0) * 0.45)
        path = VectorPath().move_to(x0, y0).cubic_to(x0 + dx, y0, x1 - dx, y1, x1, y1)
        return path.sample(steps=28)
    return [(x0, y0), (x1, y1)]


class Arrow(Shape):
    """Animated connector between two :class:`DiagramNode` anchors."""

    def __init__(
        self,
        from_node: DiagramNode,
        from_anchor: str = "E",
        to_node: DiagramNode | None = None,
        to_anchor: str = "W",
        *,
        label: str | None = None,
        style: str = "solid",
        route: str = "straight",
        arrow_head: bool = True,
        stroke: Any = "#38bdf8",
        stroke_width: float = 3.0,
        opacity: float = 1.0,
        z: int = 1,
        **extra: Any,
    ) -> None:
        if to_node is None:
            raise ValueError("Arrow requires to_node")
        self.from_node = from_node
        self.to_node = to_node
        self._grow_window: tuple[float, float, str] | None = None
        self._packet_window: tuple[float, float, Any, float, str] | None = None
        super().__init__(
            z=z,
            from_anchor=from_anchor,
            to_anchor=to_anchor,
            label=label,
            style=style,
            route=route,
            arrow_head=arrow_head,
            stroke=stroke,
            stroke_width=stroke_width,
            opacity=opacity,
            **extra,
        )

    def grow(self, start: float, end: float, *, ease: str = "ease_in_out") -> Arrow:
        """Progressively draw the connector from *start* to *end* seconds."""
        self._grow_window = (float(start), float(end), ease)
        return self

    def packet(
        self,
        start: float,
        end: float,
        *,
        color: Any = "#facc15",
        radius: float = 6.0,
        ease: str = "linear",
    ) -> Arrow:
        """Send a glowing dot traveling along this connector between *start* and *end*."""
        self._packet_window = (float(start), float(end), color, float(radius), ease)
        return self

    def _endpoints(self, t: float | None) -> tuple[Point, Point]:
        p0 = self.from_node.anchor(str(self.props["from_anchor"]), t=t)
        p1 = self.to_node.anchor(str(self.props["to_anchor"]), t=t)
        return p0, p1

    def full_points(self, t: float | None = None) -> list[Point]:
        p0, p1 = self._endpoints(t)
        return _route_points(p0, p1, str(self.props.get("route", "straight")))

    def reveal_fraction(self, t: float) -> float:
        if self._grow_window is None:
            return 1.0
        start, end, ease_name = self._grow_window
        if t < start:
            return 0.0
        if t >= end or end <= start:
            return 1.0
        return get_easing(ease_name)((t - start) / (end - start))

    def packet_position(self, t: float) -> Point | None:
        if self._packet_window is None:
            return None
        start, end, _color, _radius, ease_name = self._packet_window
        if t < start or t > end:
            return None
        u = 1.0 if end <= start else get_easing(ease_name)((t - start) / (end - start))
        return point_at_fraction(self.full_points(t), u)

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        t = p.get("_t")
        pts = self.full_points(float(t) if t is not None else None)
        xs = [pt[0] for pt in pts]
        ys = [pt[1] for pt in pts]
        pad = 36.0
        return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)

    def _draw_dotted(
        self,
        draw: ImageDraw.ImageDraw,
        pts: list[Point],
        color: tuple[int, int, int, int],
        sw: int,
        dash: float = 10.0,
        gap: float = 8.0,
    ) -> None:
        cum = polyline_arc_lengths(pts)
        if not cum or cum[-1] <= 0.0:
            return
        total = cum[-1]
        pos = 0.0
        while pos < total:
            end_pos = min(total, pos + dash)
            p_a = point_at_fraction(pts, pos / total)
            p_b = point_at_fraction(pts, end_pos / total)
            draw.line([p_a, p_b], fill=color, width=sw)
            pos += dash + gap

    def _draw_head(
        self,
        draw: ImageDraw.ImageDraw,
        pts: list[Point],
        color: tuple[int, int, int, int],
        sw: int,
    ) -> None:
        if len(pts) < 2:
            return
        x1, y1 = pts[-1]
        x0, y0 = pts[-2]
        ang = math.atan2(y1 - y0, x1 - x0)
        head_len = max(12.0, sw * 4.2)
        spread = 0.45
        p_left = (x1 - head_len * math.cos(ang - spread), y1 - head_len * math.sin(ang - spread))
        p_right = (x1 - head_len * math.cos(ang + spread), y1 - head_len * math.sin(ang + spread))
        draw.polygon([(x1, y1), p_left, p_right], fill=color)

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        t = float(p.get("_t", 0.0))
        frac = self.reveal_fraction(t)
        if frac <= 0.0:
            return

        full = self.full_points(t)
        vis = slice_polyline(full, frac)
        if len(vis) < 2:
            return

        pts = [(x - ox, y - oy) for x, y in vis]
        stroke = parse_color(p.get("stroke"))
        sw = max(1, round(float(p.get("stroke_width", 3))))
        if stroke is not None:
            if str(p.get("style", "solid")).lower() == "dotted":
                self._draw_dotted(draw, pts, stroke, sw)
            else:
                draw.line(pts, fill=stroke, width=sw, joint="curve")
            if p.get("arrow_head", True):
                self._draw_head(draw, pts, stroke, sw)

        if p.get("label") and frac >= 0.5:
            mid = point_at_fraction(full, 0.5)
            mx, my = mid[0] - ox, mid[1] - oy - 14
            font = load_font(size=15)
            bg = parse_color("#0f172acc")
            bbox = draw.textbbox((mx, my), str(p["label"]), font=font, anchor="mm")
            draw.rounded_rectangle(
                (bbox[0] - 6, bbox[1] - 3, bbox[2] + 6, bbox[3] + 3),
                radius=5,
                fill=bg,
            )
            draw.text((mx, my), str(p["label"]), font=font, fill=(226, 232, 240, 255), anchor="mm")

        pkt = self.packet_position(t)
        if pkt is not None and self._packet_window is not None:
            _, _, pkt_color, pkt_r, _ = self._packet_window
            px, py = pkt[0] - ox, pkt[1] - oy
            col = parse_color(pkt_color) or (250, 204, 21, 255)
            draw.ellipse((px - pkt_r, py - pkt_r, px + pkt_r, py + pkt_r), fill=col)
