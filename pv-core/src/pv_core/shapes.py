"""Primitive drawable shapes rendered onto offscreen RGBA layers."""

from __future__ import annotations

from pathlib import Path as FilePath
from typing import Any

from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont

from pv_core.color import parse_color
from pv_core.path import Path as VectorPath

Bounds = tuple[float, float, float, float]

_DEFAULT_FONT_CANDIDATES = (
    "DejaVuSans.ttf",
    "Arial.ttf",
    "arial.ttf",
    "segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
)

_FONT_CACHE: dict[tuple[str | None, int], ImageFont.FreeTypeFont | ImageFont.ImageFont] = {}


def load_font(font_path: str | None = None, size: int = 24) -> ImageFont.ImageFont:
    """Load a font by path, falling back to system fonts then Pillow's default."""
    key = (font_path, int(size))
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    loaded: ImageFont.ImageFont | None = None
    candidates = (font_path,) if font_path else _DEFAULT_FONT_CANDIDATES
    for candidate in candidates:
        if not candidate:
            continue
        try:
            loaded = ImageFont.truetype(candidate, size=int(size))
            break
        except OSError:
            continue

    if loaded is None:
        loaded = ImageFont.load_default()

    _FONT_CACHE[key] = loaded
    return loaded


def _apply_opacity(layer: PILImage.Image, opacity: float) -> PILImage.Image:
    op = max(0.0, min(1.0, float(opacity)))
    if op >= 1.0:
        return layer
    if op <= 0.0:
        return PILImage.new("RGBA", layer.size, (0, 0, 0, 0))
    out = layer.copy()
    alpha = out.getchannel("A")
    alpha = alpha.point(lambda a: round(a * op))
    out.putalpha(alpha)
    return out


class Shape:
    """Base class for all paintvid shapes."""

    def __init__(self, z: int = 0, **props: Any) -> None:
        self.props: dict[str, Any] = {
            "fill": None,
            "stroke": None,
            "stroke_width": 0,
            "opacity": 1.0,
            "radius": 0,
            "scale": 1.0,
            "rotation": 0.0,
        }
        self.props.update(props)
        self.z: int = int(z)
        self._insertion: int = 0

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        raise NotImplementedError

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        raise NotImplementedError

    def render(self, canvas_img: PILImage.Image, props: dict[str, Any] | None = None) -> None:
        """Render this shape onto *canvas_img* using an offscreen RGBA layer."""
        p = self.props if props is None else props
        opacity = float(p.get("opacity", 1.0))
        if opacity <= 0.0:
            return

        x0, y0, x1, y1 = self._bounds(p)
        pad = int(max(2, float(p.get("stroke_width", 0) or 0) + 2))
        lx0 = int(x0) - pad
        ly0 = int(y0) - pad
        w = max(1, int(x1) + pad - lx0)
        h = max(1, int(y1) + pad - ly0)

        layer = PILImage.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer, "RGBA")
        self._draw(draw, layer, p, (float(lx0), float(ly0)))

        # Apply opacity, then scale, then rotation around the shape center.
        layer = _apply_opacity(layer, opacity)
        center_x = (x0 + x1) / 2.0
        center_y = (y0 + y1) / 2.0
        paste_x = float(lx0)
        paste_y = float(ly0)

        scale = float(p.get("scale", 1.0))
        if scale != 1.0 and scale > 0.0:
            nw = max(1, round(layer.width * scale))
            nh = max(1, round(layer.height * scale))
            layer = layer.resize((nw, nh), PILImage.Resampling.BICUBIC)
            paste_x = center_x - (center_x - lx0) * scale
            paste_y = center_y - (center_y - ly0) * scale

        rotation = float(p.get("rotation", 0.0))
        if rotation != 0.0:
            # Rotate around layer center; adjust paste position so shape center stays fixed.
            old_cx = paste_x + layer.width / 2.0
            old_cy = paste_y + layer.height / 2.0
            layer = layer.rotate(rotation, resample=PILImage.Resampling.BICUBIC, expand=True)
            paste_x = old_cx - layer.width / 2.0
            paste_y = old_cy - layer.height / 2.0

        canvas_img.alpha_composite(layer, (round(paste_x), round(paste_y)))


class Rect(Shape):
    """Axis-aligned rectangle with optional corner radius."""

    def __init__(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: Any = "#38bdf8",
        stroke: Any = None,
        stroke_width: float = 0,
        radius: float = 0,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            x=x,
            y=y,
            w=w,
            h=h,
            fill=fill,
            stroke=stroke,
            stroke_width=stroke_width,
            radius=radius,
            opacity=opacity,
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
        x, y, w, h = float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"])
        box = (x - ox, y - oy, x + w - ox, y + h - oy)
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = round(float(p.get("stroke_width", 0) or 0))
        radius = max(0.0, float(p.get("radius", 0) or 0))
        if radius > 0:
            draw.rounded_rectangle(
                box,
                radius=radius,
                fill=fill,
                outline=stroke,
                width=sw if stroke else 0,
            )
        else:
            draw.rectangle(box, fill=fill, outline=stroke, width=sw if stroke else 0)


class Circle(Shape):
    """Circle centered at ``(cx, cy)`` with radius ``r``."""

    def __init__(
        self,
        cx: float,
        cy: float,
        r: float,
        *,
        fill: Any = "#38bdf8",
        stroke: Any = None,
        stroke_width: float = 0,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            cx=cx,
            cy=cy,
            r=r,
            fill=fill,
            stroke=stroke,
            stroke_width=stroke_width,
            opacity=opacity,
            **extra,
        )

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        cx, cy, r = float(p["cx"]), float(p["cy"]), float(p["r"])
        return (cx - r, cy - r, cx + r, cy + r)

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        cx, cy, r = float(p["cx"]), float(p["cy"]), float(p["r"])
        box = (cx - r - ox, cy - r - oy, cx + r - ox, cy + r - oy)
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = round(float(p.get("stroke_width", 0) or 0))
        draw.ellipse(box, fill=fill, outline=stroke, width=sw if stroke else 0)


class Ellipse(Shape):
    """Ellipse bounded by ``(x, y, x + w, y + h)``."""

    def __init__(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: Any = "#a78bfa",
        stroke: Any = None,
        stroke_width: float = 0,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            x=x,
            y=y,
            w=w,
            h=h,
            fill=fill,
            stroke=stroke,
            stroke_width=stroke_width,
            opacity=opacity,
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
        x, y, w, h = float(p["x"]), float(p["y"]), float(p["w"]), float(p["h"])
        box = (x - ox, y - oy, x + w - ox, y + h - oy)
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = round(float(p.get("stroke_width", 0) or 0))
        draw.ellipse(box, fill=fill, outline=stroke, width=sw if stroke else 0)


class Polygon(Shape):
    """Closed polygon from a list of ``(x, y)`` vertices."""

    def __init__(
        self,
        points: list[tuple[float, float]],
        *,
        fill: Any = "#34d399",
        stroke: Any = None,
        stroke_width: float = 0,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            points=list(points),
            fill=fill,
            stroke=stroke,
            stroke_width=stroke_width,
            opacity=opacity,
            **extra,
        )

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        pts = p["points"]
        if not pts:
            return (0.0, 0.0, 1.0, 1.0)
        xs = [float(pt[0]) for pt in pts]
        ys = [float(pt[1]) for pt in pts]
        return (min(xs), min(ys), max(xs), max(ys))

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        pts = [(float(x) - ox, float(y) - oy) for x, y in p["points"]]
        if len(pts) < 2:
            return
        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = round(float(p.get("stroke_width", 0) or 0))
        draw.polygon(pts, fill=fill, outline=stroke, width=sw if stroke else 0)


class Line(Shape):
    """Straight line segment from ``(x1, y1)`` to ``(x2, y2)``."""

    def __init__(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        stroke: Any = "white",
        stroke_width: float = 2,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            x1=x1,
            y1=y1,
            x2=x2,
            y2=y2,
            stroke=stroke,
            stroke_width=stroke_width,
            opacity=opacity,
            **extra,
        )

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        x1, y1, x2, y2 = float(p["x1"]), float(p["y1"]), float(p["x2"]), float(p["y2"])
        return (min(x1, x2), min(y1, y2), max(x1, x2), max(y1, y2))

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        stroke = parse_color(p.get("stroke"))
        if stroke is None:
            return
        sw = max(1, round(float(p.get("stroke_width", 2) or 2)))
        draw.line(
            [
                (float(p["x1"]) - ox, float(p["y1"]) - oy),
                (float(p["x2"]) - ox, float(p["y2"]) - oy),
            ],
            fill=stroke,
            width=sw,
        )


class Text(Shape):
    """Text label with optional background pill and stroke."""

    def __init__(
        self,
        text: str,
        x: float,
        y: float,
        *,
        font: str | None = None,
        size: int = 24,
        color: Any = "white",
        anchor: str = "la",
        bg: Any = None,
        bg_padding: float = 6,
        bg_radius: float = 0,
        stroke: Any = None,
        stroke_width: float = 0,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        super().__init__(
            z=z,
            text=text,
            x=x,
            y=y,
            font=font,
            size=size,
            color=color,
            anchor=anchor,
            bg=bg,
            bg_padding=bg_padding,
            bg_radius=bg_radius,
            stroke=stroke,
            stroke_width=stroke_width,
            opacity=opacity,
            **extra,
        )

    def _measure_bbox(self, p: dict[str, Any]) -> Bounds:
        font_obj = load_font(p.get("font"), int(p.get("size", 24)))
        dummy = PILImage.new("RGBA", (1, 1), (0, 0, 0, 0))
        d = ImageDraw.Draw(dummy)
        x, y = float(p["x"]), float(p["y"])
        sw = round(float(p.get("stroke_width", 0) or 0))
        bbox = d.textbbox(
            (x, y),
            str(p["text"]),
            font=font_obj,
            anchor=str(p.get("anchor", "la")),
            stroke_width=sw,
        )
        bg_pad = float(p.get("bg_padding", 0) or 0) if p.get("bg") is not None else 0.0
        return (bbox[0] - bg_pad, bbox[1] - bg_pad, bbox[2] + bg_pad, bbox[3] + bg_pad)

    def measure(self, props: dict[str, Any] | None = None) -> tuple[float, float]:
        """Return ``(width, height)`` of this text element's bounding box."""
        x0, y0, x1, y1 = self._measure_bbox(self.props if props is None else props)
        return (x1 - x0, y1 - y0)

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        return self._measure_bbox(p)

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        font_obj = load_font(p.get("font"), int(p.get("size", 24)))
        x, y = float(p["x"]) - ox, float(p["y"]) - oy
        color = parse_color(p.get("color")) or (255, 255, 255, 255)
        stroke = parse_color(p.get("stroke"))
        sw = round(float(p.get("stroke_width", 0) or 0)) if stroke else 0
        bg = parse_color(p.get("bg"))
        if bg is not None:
            bx0, by0, bx1, by1 = self._measure_bbox(p)
            rect = (bx0 - ox, by0 - oy, bx1 - ox, by1 - oy)
            bg_r = max(0.0, float(p.get("bg_radius", 0) or 0))
            if bg_r > 0:
                draw.rounded_rectangle(rect, radius=bg_r, fill=bg)
            else:
                draw.rectangle(rect, fill=bg)

        draw.text(
            (x, y),
            str(p["text"]),
            font=font_obj,
            fill=color,
            anchor=str(p.get("anchor", "la")),
            stroke_width=sw,
            stroke_fill=stroke,
        )


class Image(Shape):
    """Raster image placed at ``(x, y)`` with optional resize to ``(w, h)``."""

    def __init__(
        self,
        source: str | FilePath | PILImage.Image,
        x: float,
        y: float,
        w: float | None = None,
        h: float | None = None,
        *,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        if isinstance(source, PILImage.Image):
            self._base_image = source.convert("RGBA")
            path_str = None
        else:
            path_str = str(source)
            with PILImage.open(source) as im:
                self._base_image = im.convert("RGBA")

        self._resize_cache: dict[tuple[int, int], PILImage.Image] = {}
        bw, bh = self._base_image.size
        super().__init__(
            z=z,
            path=path_str,
            x=x,
            y=y,
            w=float(bw if w is None else w),
            h=float(bh if h is None else h),
            opacity=opacity,
            **extra,
        )

    def _get_resized(self, w: int, h: int) -> PILImage.Image:
        key = (max(1, w), max(1, h))
        if key not in self._resize_cache:
            if self._base_image.size == key:
                self._resize_cache[key] = self._base_image
            else:
                self._resize_cache[key] = self._base_image.resize(
                    key, PILImage.Resampling.LANCZOS
                )
        return self._resize_cache[key]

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
        x, y = float(p["x"]), float(p["y"])
        w = max(1, round(float(p["w"])))
        h = max(1, round(float(p["h"])))
        img = self._get_resized(w, h)
        layer.alpha_composite(img, (round(x - ox), round(y - oy)))


class PathShape(Shape):
    """Drawable shape built from a :class:`pv_core.path.Path`."""

    def __init__(
        self,
        path: VectorPath,
        *,
        fill: Any = None,
        stroke: Any = "white",
        stroke_width: float = 2,
        closed: bool | None = None,
        steps: int = 24,
        opacity: float = 1.0,
        z: int = 0,
        **extra: Any,
    ) -> None:
        is_closed = path.is_closed if closed is None else bool(closed)
        super().__init__(
            z=z,
            path=path,
            fill=fill,
            stroke=stroke,
            stroke_width=stroke_width,
            closed=is_closed,
            steps=steps,
            opacity=opacity,
            **extra,
        )

    def _bounds(self, p: dict[str, Any]) -> Bounds:
        pts = p["path"].sample(int(p.get("steps", 24)))
        if not pts:
            return (0.0, 0.0, 1.0, 1.0)
        xs = [pt[0] for pt in pts]
        ys = [pt[1] for pt in pts]
        return (min(xs), min(ys), max(xs), max(ys))

    def _draw(
        self,
        draw: ImageDraw.ImageDraw,
        layer: PILImage.Image,
        p: dict[str, Any],
        offset: tuple[float, float],
    ) -> None:
        ox, oy = offset
        pts = [(x - ox, y - oy) for x, y in p["path"].sample(int(p.get("steps", 24)))]
        if len(pts) < 2:
            return

        fill = parse_color(p.get("fill"))
        stroke = parse_color(p.get("stroke"))
        sw = max(1, round(float(p.get("stroke_width", 2) or 2)))
        is_closed = bool(p.get("closed", False))

        if fill is not None and len(pts) >= 3:
            draw.polygon(pts, fill=fill)

        if stroke is not None:
            draw_pts = list(pts)
            if is_closed and draw_pts[0] != draw_pts[-1]:
                draw_pts.append(draw_pts[0])
            draw.line(draw_pts, fill=stroke, width=sw, joint="curve")
