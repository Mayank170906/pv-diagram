"""Canvas-level animated Camera transform and screen-space caption overlay."""

from __future__ import annotations

from typing import Any

from PIL import Image as PILImage
from PIL import ImageDraw, ImageFont
from pv_anim import Canvas, KeyframeTrack, get_easing
from pv_diagram.nodes import DiagramNode


def _load_caption_font(size: int = 24) -> ImageFont.ImageFont:
    for name in (
        "DejaVuSans.ttf",
        "Arial.ttf",
        "arial.ttf",
        "segoeui.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
    ):
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def _parse_bg_rgba(bg: Any) -> tuple[int, int, int, int]:
    if isinstance(bg, str) and bg.startswith("#") and len(bg) in {7, 9}:
        r = int(bg[1:3], 16)
        g = int(bg[3:5], 16)
        b = int(bg[5:7], 16)
        a = int(bg[7:9], 16) if len(bg) == 9 else 255
        return (r, g, b, a)
    return (15, 23, 42, 255)


class Camera:
    """Animated 2D camera applied as a canvas-level translate + zoom transform."""

    def __init__(self, canvas: Canvas, *, attach: bool = True) -> None:
        self.canvas = canvas
        self.default_cx = canvas.width / 2.0
        self.default_cy = canvas.height / 2.0
        self._cx_kfs: list[tuple[float, float]] = [(0.0, self.default_cx)]
        self._cy_kfs: list[tuple[float, float]] = [(0.0, self.default_cy)]
        self._zoom_kfs: list[tuple[float, float]] = [(0.0, 1.0)]
        self._ease_name: str = "ease_in_out"
        self._follow_target: tuple[DiagramNode, float, float | None] | None = None
        self._captions: list[tuple[float, float, str]] = []
        self._orig_render = canvas.render_frame
        if attach:
            self.attach()

    def attach(self) -> Camera:
        """Hook into ``canvas.render_frame`` so frames include camera + captions."""
        if getattr(self.canvas, "_pv_camera", None) is self:
            return self
        self._orig_render = self.canvas.render_frame

        def _wrapped(t: float | None = None) -> PILImage.Image:
            time_val = 0.0 if t is None else float(t)
            base = self._orig_render(time_val)
            return self.apply(base, time_val)

        self.canvas.render_frame = _wrapped  # type: ignore[method-assign]
        self.canvas._pv_camera = self  # type: ignore[attr-defined]
        return self

    def add_caption(self, text: str, start: float, end: float) -> Camera:
        """Schedule a screen-space caption pill drawn after the camera transform."""
        self._captions.append((float(start), float(end), str(text)))
        return self

    def _target_center_and_zoom(
        self,
        target: DiagramNode | tuple[float, ...] | None,
        zoom: float | None = None,
    ) -> tuple[float, float, float]:
        if target is None or target == "reset":
            return (self.default_cx, self.default_cy, 1.0 if zoom is None else float(zoom))
        if isinstance(target, DiagramNode):
            cx, cy = target.anchor("center")
            if zoom is None:
                nw = max(1.0, float(target.props["w"]))
                nh = max(1.0, float(target.props["h"]))
                zx = (self.canvas.width * 0.55) / nw
                zy = (self.canvas.height * 0.55) / nh
                eff_zoom = max(1.0, min(2.4, min(zx, zy)))
            else:
                eff_zoom = float(zoom)
            return (cx, cy, eff_zoom)
        if isinstance(target, tuple) and len(target) == 2:
            return (float(target[0]), float(target[1]), 1.0 if zoom is None else float(zoom))
        if isinstance(target, tuple) and len(target) == 4:
            x, y, w, h = (float(v) for v in target)
            zx = self.canvas.width / max(1.0, w)
            zy = self.canvas.height / max(1.0, h)
            eff_zoom = min(zx, zy) if zoom is None else float(zoom)
            return (x + w / 2.0, y + h / 2.0, eff_zoom)
        raise TypeError(f"Unsupported camera target: {target!r}")

    def _current_at(self, kfs: list[tuple[float, float]], t: float) -> float:
        track = KeyframeTrack(kfs, get_easing(self._ease_name))
        return float(track.value_at(t))

    def pan_to(
        self,
        target: DiagramNode | tuple[float, float],
        dur: float,
        *,
        start: float | None = None,
        ease: str = "ease_in_out",
    ) -> Camera:
        self._ease_name = ease
        t0 = self._cx_kfs[-1][0] if start is None else float(start)
        cx, cy, _ = self._target_center_and_zoom(target)
        self._cx_kfs.append((t0, self._current_at(self._cx_kfs, t0)))
        self._cy_kfs.append((t0, self._current_at(self._cy_kfs, t0)))
        self._cx_kfs.append((t0 + float(dur), cx))
        self._cy_kfs.append((t0 + float(dur), cy))
        return self

    def zoom_to(
        self,
        region_or_node: DiagramNode | tuple[float, ...] | None,
        dur: float,
        *,
        start: float | None = None,
        zoom: float | None = None,
        ease: str = "ease_in_out",
    ) -> Camera:
        self._ease_name = ease
        t0 = self._zoom_kfs[-1][0] if start is None else float(start)
        t1 = t0 + float(dur)
        cx, cy, z = self._target_center_and_zoom(region_or_node, zoom=zoom)
        self._cx_kfs.append((t0, self._current_at(self._cx_kfs, t0)))
        self._cy_kfs.append((t0, self._current_at(self._cy_kfs, t0)))
        self._zoom_kfs.append((t0, self._current_at(self._zoom_kfs, t0)))
        self._cx_kfs.append((t1, cx))
        self._cy_kfs.append((t1, cy))
        self._zoom_kfs.append((t1, z))
        return self

    def reset(
        self,
        dur: float,
        *,
        start: float | None = None,
        ease: str = "ease_in_out",
    ) -> Camera:
        return self.zoom_to(None, dur, start=start, zoom=1.0, ease=ease)

    def follow(self, node: DiagramNode, *, start: float = 0.0, end: float | None = None) -> Camera:
        self._follow_target = (node, float(start), None if end is None else float(end))
        return self

    def state_at(self, t: float) -> tuple[float, float, float]:
        """Return ``(cx, cy, zoom)`` at time *t*."""
        if self._follow_target is not None:
            node, fstart, fend = self._follow_target
            if t >= fstart and (fend is None or t <= fend):
                fx, fy = node.anchor("center", t=t)
                z = max(0.1, self._current_at(self._zoom_kfs, t))
                return (fx, fy, z)
        cx = self._current_at(self._cx_kfs, t)
        cy = self._current_at(self._cy_kfs, t)
        z = max(0.1, self._current_at(self._zoom_kfs, t))
        return (cx, cy, z)

    def _draw_caption(self, frame: PILImage.Image, t: float) -> PILImage.Image:
        active = [txt for s, e, txt in self._captions if s <= t <= e]
        if not active:
            return frame
        text = active[-1]
        overlay = PILImage.new("RGBA", frame.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay, "RGBA")
        font = _load_caption_font(24)
        mx, my = frame.width / 2.0, frame.height - 54.0
        bbox = d.textbbox((mx, my), text, font=font, anchor="mm")
        pad_x, pad_y = 22, 12
        d.rounded_rectangle(
            (bbox[0] - pad_x, bbox[1] - pad_y, bbox[2] + pad_x, bbox[3] + pad_y),
            radius=14,
            fill=(15, 23, 42, 225),
            outline=(56, 189, 248, 255),
            width=2,
        )
        d.text((mx, my), text, font=font, fill=(248, 250, 252, 255), anchor="mm")
        out = frame.copy()
        out.alpha_composite(overlay)
        return out

    def apply(self, frame: PILImage.Image, t: float) -> PILImage.Image:
        """Apply camera translate + zoom to *frame* at time *t*, then draw captions."""
        cx, cy, zoom = self.state_at(t)
        w, h = frame.size
        if abs(zoom - 1.0) < 1e-3 and abs(cx - w / 2.0) < 0.5 and abs(cy - h / 2.0) < 0.5:
            return self._draw_caption(frame, t)

        view_w = w / zoom
        view_h = h / zoom
        left = cx - view_w / 2.0
        top = cy - view_h / 2.0

        # Pad the source image so zooming/panning near edges fills cleanly with canvas background.
        bg = _parse_bg_rgba(self.canvas.background)
        pad_x = max(0, round(max(-left, (left + view_w) - w))) + 4
        pad_y = max(0, round(max(-top, (top + view_h) - h))) + 4
        if pad_x > 0 or pad_y > 0:
            padded = PILImage.new("RGBA", (w + 2 * pad_x, h + 2 * pad_y), bg)
            padded.alpha_composite(frame, (pad_x, pad_y))
            crop_box = (
                round(left + pad_x),
                round(top + pad_y),
                round(left + pad_x + view_w),
                round(top + pad_y + view_h),
            )
            cropped = padded.crop(crop_box)
        else:
            cropped = frame.crop((round(left), round(top), round(left + view_w), round(top + view_h)))

        transformed = cropped.resize((w, h), PILImage.Resampling.BICUBIC)
        return self._draw_caption(transformed, t)
