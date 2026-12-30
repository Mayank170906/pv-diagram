"""Color parsing utilities returning RGBA (0..255) tuples."""

from __future__ import annotations

import re

from PIL import ImageColor

RGBA = tuple[int, int, int, int]

_NAMED_EXTRAS: dict[str, RGBA] = {
    "transparent": (0, 0, 0, 0),
    "none": (0, 0, 0, 0),
}

_RGB_RE = re.compile(r"^rgb\(\s*([^,]+)\s*,\s*([^,]+)\s*,\s*([^,]+)\s*\)$", re.IGNORECASE)
_RGBA_RE = re.compile(
    r"^rgba\(\s*([^,]+)\s*,\s*([^,]+)\s*,\s*([^,]+)\s*,\s*([^,]+)\s*\)$",
    re.IGNORECASE,
)


def _clamp_byte(val: float) -> int:
    return max(0, min(255, round(val)))


def _parse_alpha(raw: str | float) -> int:
    if isinstance(raw, str):
        text = raw.strip()
        if "." in text:
            return _clamp_byte(float(text) * 255.0)
        num = float(text)
        if 0.0 <= num <= 1.0 and text in {"0", "1"}:
            return 0 if text == "0" else 255
        return _clamp_byte(num)
    if isinstance(raw, float):
        if 0.0 <= raw <= 1.0:
            return _clamp_byte(raw * 255.0)
        return _clamp_byte(raw)
    return _clamp_byte(raw)


def parse_color(value: str | tuple[int, ...] | list[int] | None) -> RGBA | None:
    """Parse hex, rgb(), rgba(), named color, or RGB(A) tuple into an RGBA tuple.

    Returns ``None`` if *value* is ``None``.
    """
    if value is None:
        return None

    if isinstance(value, (tuple, list)):
        if len(value) == 3:
            return (_clamp_byte(value[0]), _clamp_byte(value[1]), _clamp_byte(value[2]), 255)
        if len(value) == 4:
            return (
                _clamp_byte(value[0]),
                _clamp_byte(value[1]),
                _clamp_byte(value[2]),
                _parse_alpha(value[3]),
            )
        raise ValueError(f"Expected 3- or 4-tuple for color, got {value!r}")

    if not isinstance(value, str):
        raise TypeError(f"Unsupported color value: {value!r}")

    text = value.strip()
    lower = text.lower()
    if lower in _NAMED_EXTRAS:
        return _NAMED_EXTRAS[lower]

    if text.startswith("#"):
        hex_part = text[1:]
        if len(hex_part) == 3:
            r, g, b = (int(c * 2, 16) for c in hex_part)
            return (r, g, b, 255)
        if len(hex_part) == 4:
            r, g, b, a = (int(c * 2, 16) for c in hex_part)
            return (r, g, b, a)
        if len(hex_part) == 6:
            r = int(hex_part[0:2], 16)
            g = int(hex_part[2:4], 16)
            b = int(hex_part[4:6], 16)
            return (r, g, b, 255)
        if len(hex_part) == 8:
            r = int(hex_part[0:2], 16)
            g = int(hex_part[2:4], 16)
            b = int(hex_part[4:6], 16)
            a = int(hex_part[6:8], 16)
            return (r, g, b, a)
        raise ValueError(f"Invalid hex color: {value!r}")

    m = _RGB_RE.match(text)
    if m:
        r, g, b = (float(g_val) for g_val in m.groups())
        return (_clamp_byte(r), _clamp_byte(g), _clamp_byte(b), 255)

    m = _RGBA_RE.match(text)
    if m:
        r_s, g_s, b_s, a_s = m.groups()
        return (
            _clamp_byte(float(r_s)),
            _clamp_byte(float(g_s)),
            _clamp_byte(float(b_s)),
            _parse_alpha(a_s),
        )

    try:
        r, g, b, a = ImageColor.getcolor(text, "RGBA")
        return (int(r), int(g), int(b), int(a))
    except ValueError as exc:
        raise ValueError(f"Invalid color string: {value!r}") from exc
