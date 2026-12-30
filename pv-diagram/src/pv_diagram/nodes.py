"""Diagram node shapes with anchor math for connectors."""

from __future__ import annotations

from typing import Any

from PIL import Image as PILImage
from PIL import ImageDraw
from pv_core.color import parse_color
from pv_core.shapes import Bounds, Shape, load_font

Anchor = tuple[float, float]


class DiagramNode(Shape):
    """Base box-like diagram node with N/E/S/W/NE/NW/SE/SW/center anchors."""

    default_fill: str = "#1e293b"
    default_stroke: str = "#38bdf8"
    default_accent: str = "#38bdf8"

    def __init__(
        self,
        label: str,
        x: float = 0.0,
        y: float = 0.0,
        w: float = 190.0,
        h: float = 88.0,
        *,
        subtitle: str | None = None,
        fill: Any = None,
        stroke: Any = None,
        accent: Any = None,
        stroke_width: float = 2.5,
        radius: float = 12.0,
        text_color: Any = "#f8fafc",
        subtitle_color: Any = "#94a3b8",
        font_size: int = 20,
        subtitle_size: int = 13,
        opacity: float = 1.0,
        z: int = 2,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            label=label,
            subtitle=subtitle,
            x=float(x),
            y=float(y),
            w=float(w),
            h=float(h),
            fill=self.default_fill if fill is None else fill,
            stroke=self.default_stroke if stroke is None else stroke,
            accent=self.default_accent if accent is None else accent,
            stroke_width=stroke_width,
            radius=radius,
            text_color=text_color,
            subtitle_color=subtitle_color,
            font_size=font_size,
            subtitle_size=subtitle_size,
            opacity=opacity,
            **extra,
        )

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        x, y, w, h = float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"])
        return (x, y, x + w, y + h)

    def anchor(self, name: str = "center", *, t: float | None = None) -> Anchor:
        """Return ``(x, y)`` for anchor *name* (optionally resolved at time *t*)."""
        p = self.resolve(t) if (t is not None and hasattr(self, "resolve")) else self.props
        x, y, w, h = float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"])
        cx, cy = x + w / 2.0, y + h / 2.0
        key = name.strip().upper()
        table: dict[str, Anchor] = {
            "CENTER": (cx, cy),
            "C": (cx, cy),
            "N": (cx, y),
            "S": (cx, y + h),
            "E": (x + w, cy),
            "W": (x, cy),
            "NE": (x + w, y),
            "NW": (x, y),
            "SE": (x + w, y + h),
            "SW": (x, y + h),
        }
        if key not in table:
            raise ValueError(f"Unknown anchor {name!r}. Valid: {sorted(table)}")
        return table[key]

    def _draw_labels(
        self,
        draw: ImageDraw.ImageDraw,
        p: dict[str, Any],
        offset: tuple[float, float],
        *,
        y_shift: float = 0.0,
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        cx, cy = x + w / 2.0, y + h / 2.0 + y_shift
        label_font = load_font(size=int(p.get("font_size", 20)))
        sub_font = load_font(size=int(p.get("subtitle_size", 13)))
        tc = parse_color(p.get("text_color")) or (248, 250, 252, 255)
        sc = parse_color(p.get("subtitle_color")) or (148, 163, 184, 255)
        sub = p.get("subtitle")
        if sub:
            draw.text((cx, cy - 10), str(p["label"]), font=label_font, fill=tc, anchor="mm")
            draw.text((cx, cy + 15), str(sub), font=sub_font, fill=sc, anchor="mm")
        else:
            draw.text((cx, cy), str(p["label"]), font=label_font, fill=tc, anchor="mm")

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        box = (x, y, x + w, y + h)
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = max(1, round(float(p.get("stroke_width", 2))))
        r = max(0.0, float(p.get("radius", 12)))
        draw.rounded_rectangle(box, radius=r, fill=fill, outline=stroke, width=sw if stroke else 0)
        self._draw_labels(draw, p, offset)


class ModuleNode(DiagramNode):
    """Software module box with colored top accent strip."""

    default_fill = "#1e293b"
    default_stroke = "#38bdf8"
    default_accent = "#38bdf8"

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        accent = parse_color(p.get("accent"))
        sw = max(1, round(float(p.get("stroke_width", 2))))
        r = max(0.0, float(p.get("radius", 12)))
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=r,
            fill=fill,
            outline=stroke,
            width=sw if stroke else 0,
        )
        if accent is not None:
            draw.rounded_rectangle((x + 12, y + 6, x + w - 12, y + 11), radius=2, fill=accent)
        self._draw_labels(draw, p, offset, y_shift=4.0)


class ClassNode(DiagramNode):
    """UML-style class box with header divider."""

    default_fill = "#172033"
    default_stroke = "#a78bfa"
    default_accent = "#a78bfa"

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = max(1, round(float(p.get("stroke_width", 2))))
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=6,
            fill=fill,
            outline=stroke,
            width=sw if stroke else 0,
        )
        header_y = y + min(36.0, h * 0.42)
        if stroke is not None:
            draw.line([(x, header_y), (x + w, header_y)], fill=stroke, width=max(1, sw - 1))
        tc = parse_color(p.get("text_color")) or (248, 250, 252, 255)
        sc = parse_color(p.get("subtitle_color")) or (148, 163, 184, 255)
        draw.text(
            (x + w / 2.0, (y + header_y) / 2.0),
            str(p["label"]),
            font=load_font(size=int(p.get("font_size", 18))),
            fill=tc,
            anchor="mm",
        )
        if p.get("subtitle"):
            draw.text(
                (x + w / 2.0, (header_y + y + h) / 2.0),
                str(p["subtitle"]),
                font=load_font(size=int(p.get("subtitle_size", 13))),
                fill=sc,
                anchor="mm",
            )


class ServiceNode(DiagramNode):
    """Service node rendered as a rounded pill with left accent stripe."""

    default_fill = "#132a2e"
    default_stroke = "#10b981"
    default_accent = "#34d399"

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        accent = parse_color(p.get("accent"))
        sw = max(1, round(float(p.get("stroke_width", 2))))
        r = min(h / 2.0, max(16.0, float(p.get("radius", 24))))
        draw.rounded_rectangle(
            (x, y, x + w, y + h),
            radius=r,
            fill=fill,
            outline=stroke,
            width=sw if stroke else 0,
        )
        if accent is not None:
            draw.ellipse((x + 14, y + h / 2.0 - 6, x + 26, y + h / 2.0 + 6), fill=accent)
        self._draw_labels(draw, p, offset)


class DbNode(DiagramNode):
    """Database cylinder node."""

    default_fill = "#231942"
    default_stroke = "#f59e0b"
    default_accent = "#fbbf24"

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = max(1, round(float(p.get("stroke_width", 2))))
        cap_h = min(22.0, h * 0.28)
        draw.rectangle((x, y + cap_h / 2.0, x + w, y + h - cap_h / 2.0), fill=fill)
        draw.ellipse(
            (x, y + h - cap_h, x + w, y + h),
            fill=fill,
            outline=stroke,
            width=sw if stroke else 0,
        )
        if stroke is not None:
            draw.line([(x, y + cap_h / 2.0), (x, y + h - cap_h / 2.0)], fill=stroke, width=sw)
            draw.line(
                [(x + w, y + cap_h / 2.0), (x + w, y + h - cap_h / 2.0)],
                fill=stroke,
                width=sw,
            )
        draw.ellipse(
            (x, y, x + w, y + cap_h),
            fill=fill,
            outline=stroke,
            width=sw if stroke else 0,
        )
        self._draw_labels(draw, p, offset, y_shift=cap_h * 0.2)


class ActorNode(DiagramNode):
    """Minimal actor/user icon with label below."""

    default_fill = "#1e293b"
    default_stroke = "#e2e8f0"
    default_accent = "#38bdf8"

    def __init__(
        self,
        label: str,
        x: float = 0.0,
        y: float = 0.0,
        w: float = 110.0,
        h: float = 120.0,
        **kwargs: Any,
    ) -> None:
        super().__init__(label, x=x, y=y, w=w, h=h, **kwargs)

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        x, y, w, h = float(p["x"]) - ox, float(p["y"]) - oy, float(p["w"]), float(p["h"])
        cx = x + w / 2.0
        stroke = parse_color(p.get("stroke")) or (226, 232, 240, 255)
        sw = max(2, round(float(p.get("stroke_width", 3))))
        hr = min(w, h) * 0.16
        head_cy = y + hr + 6
        draw.ellipse((cx - hr, head_cy - hr, cx + hr, head_cy + hr), outline=stroke, width=sw)
        body_top = head_cy + hr
        body_bot = y + h * 0.62
        draw.line([(cx, body_top), (cx, body_bot)], fill=stroke, width=sw)
        arm_y = body_top + (body_bot - body_top) * 0.35
        draw.line([(cx - hr * 1.4, arm_y), (cx + hr * 1.4, arm_y)], fill=stroke, width=sw)
        draw.line([(cx, body_bot), (cx - hr * 1.1, y + h * 0.78)], fill=stroke, width=sw)
        draw.line([(cx, body_bot), (cx + hr * 1.1, y + h * 0.78)], fill=stroke, width=sw)
        tc = parse_color(p.get("text_color")) or (248, 250, 252, 255)
        draw.text(
            (cx, y + h - 8),
            str(p["label"]),
            font=load_font(size=int(p.get("font_size", 16))),
            fill=tc,
            anchor="mb",
        )
