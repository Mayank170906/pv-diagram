"""JSON scene loader and validator for paintvid (pv-dsl)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pv_render  # noqa: F401 - ensures Canvas.render is attached
from pv_anim import Canvas
from pv_core import (
    Circle,
    Ellipse,
    Image,
    Line,
    PathShape,
    Polygon,
    Rect,
    Shape,
    Text,
)
from pv_core import Path as VectorPath
from pv_diagram import (
    Arrow,
    DiagramNode,
    build_architecture,
    build_class,
    build_component,
    build_dataflow,
    build_sequence,
)
from pv_focus import Story
from pv_frames import AnimatedSprite, SpriteShape


class SceneValidationError(ValueError):
    """Raised when a declarative scene dict/JSON fails validation."""

    def __init__(self, location: str, message: str) -> None:
        self.location = location
        super().__init__(f"{location}: {message}")


def _require_dict(val: Any, loc: str) -> dict[str, Any]:
    if not isinstance(val, dict):
        raise SceneValidationError(loc, f"expected object, got {type(val).__name__}")
    return val


def _require_list(val: Any, loc: str) -> list[Any]:
    if not isinstance(val, list):
        raise SceneValidationError(loc, f"expected array, got {type(val).__name__}")
    return val


def _apply_anim(shape: Shape, spec: dict[str, Any], loc: str) -> None:
    if "show" in spec:
        win = _require_list(spec["show"], f"{loc}.show")
        if len(win) not in {1, 2}:
            raise SceneValidationError(f"{loc}.show", "expected [start] or [start, end]")
        start = float(win[0])
        end = None if len(win) == 1 or win[1] is None else float(win[1])
        shape.show(start, end)  # type: ignore[attr-defined]

    if "animate" in spec:
        anims = _require_dict(spec["animate"], f"{loc}.animate")
        for prop, cfg in anims.items():
            aloc = f"{loc}.animate.{prop}"
            if isinstance(cfg, list):
                kfs_raw = cfg
                ease = "ease_in_out"
            elif isinstance(cfg, dict):
                if "keyframes" not in cfg:
                    raise SceneValidationError(aloc, "missing 'keyframes'")
                kfs_raw = _require_list(cfg["keyframes"], f"{aloc}.keyframes")
                ease = str(cfg.get("ease", "ease_in_out"))
            else:
                raise SceneValidationError(aloc, "expected keyframe list or {keyframes, ease}")
            kfs: list[tuple[float, Any]] = []
            for i, pair in enumerate(kfs_raw):
                if not isinstance(pair, (list, tuple)) or len(pair) != 2:
                    raise SceneValidationError(f"{aloc}.keyframes[{i}]", "expected [t, value]")
                kfs.append((float(pair[0]), pair[1]))
            shape.animate(prop, kfs, ease=ease)  # type: ignore[attr-defined]


def _build_shape(raw: dict[str, Any], loc: str, base_dir: Path) -> Shape:
    kind = str(raw.get("type", "")).lower()
    if not kind:
        raise SceneValidationError(loc, "missing required field 'type'")
    z = int(raw.get("z", 0))
    common = {k: raw[k] for k in ("fill", "stroke", "stroke_width", "opacity", "radius") if k in raw}

    try:
        if kind == "rect":
            return Rect(raw["x"], raw["y"], raw["w"], raw["h"], z=z, **common)
        if kind == "circle":
            return Circle(raw["cx"], raw["cy"], raw["r"], z=z, **common)
        if kind == "ellipse":
            return Ellipse(raw["x"], raw["y"], raw["w"], raw["h"], z=z, **common)
        if kind == "polygon":
            pts = [tuple(p) for p in _require_list(raw["points"], f"{loc}.points")]
            return Polygon(pts, z=z, **common)
        if kind == "line":
            return Line(
                raw["x1"],
                raw["y1"],
                raw["x2"],
                raw["y2"],
                z=z,
                stroke=raw.get("stroke", "white"),
                stroke_width=raw.get("stroke_width", 2),
                opacity=raw.get("opacity", 1.0),
            )
        if kind == "text":
            return Text(
                str(raw["text"]),
                raw["x"],
                raw["y"],
                size=int(raw.get("size", 24)),
                color=raw.get("color", "white"),
                anchor=str(raw.get("anchor", "la")),
                bg=raw.get("bg"),
                bg_padding=float(raw.get("bg_padding", 6)),
                bg_radius=float(raw.get("bg_radius", 0)),
                opacity=float(raw.get("opacity", 1.0)),
                z=z,
            )
        if kind == "image":
            src = Path(str(raw["path"]))
            if not src.is_absolute():
                src = base_dir / src
            return Image(src, raw["x"], raw["y"], w=raw.get("w"), h=raw.get("h"), z=z)
        if kind == "path":
            vp = VectorPath()
            for ci, cmd in enumerate(_require_list(raw["commands"], f"{loc}.commands")):
                op = str(cmd[0]).lower()
                args = cmd[1:]
                if op == "m":
                    vp.move_to(args[0], args[1])
                elif op == "l":
                    vp.line_to(args[0], args[1])
                elif op == "q":
                    vp.quad_to(args[0], args[1], args[2], args[3])
                elif op == "c":
                    vp.cubic_to(args[0], args[1], args[2], args[3], args[4], args[5])
                elif op == "z":
                    vp.close()
                else:
                    raise SceneValidationError(f"{loc}.commands[{ci}]", f"unknown command {op!r}")
            return PathShape(
                vp,
                fill=raw.get("fill"),
                stroke=raw.get("stroke", "white"),
                stroke_width=raw.get("stroke_width", 2),
                opacity=raw.get("opacity", 1.0),
                z=z,
            )
    except KeyError as exc:
        raise SceneValidationError(loc, f"missing required field {exc.args[0]!r} for {kind!r}") from exc

    raise SceneValidationError(loc, f"unknown shape type {kind!r}")


def _build_sprite(raw: dict[str, Any], loc: str, base_dir: Path) -> SpriteShape:
    source = str(raw.get("source", "sheet")).lower()
    fps = float(raw.get("fps", 8.0))
    loop = bool(raw.get("loop", True))
    if source == "sheet":
        if "path" not in raw or "rows" not in raw or "cols" not in raw:
            raise SceneValidationError(loc, "sheet sprite requires 'path', 'rows', and 'cols'")
        path = Path(str(raw["path"]))
        if not path.is_absolute():
            path = base_dir / path
        sprite = AnimatedSprite.from_sheet(path, int(raw["rows"]), int(raw["cols"]), fps=fps, loop=loop)
    elif source == "images":
        paths_raw = _require_list(raw.get("paths", []), f"{loc}.paths")
        paths = [Path(str(p)) if Path(str(p)).is_absolute() else base_dir / str(p) for p in paths_raw]
        sprite = AnimatedSprite.from_images(paths, fps=fps, loop=loop)
    else:
        raise SceneValidationError(loc, f"unsupported sprite source {source!r}")

    return SpriteShape(
        sprite,
        float(raw.get("x", 0.0)),
        float(raw.get("y", 0.0)),
        w=raw.get("w"),
        h=raw.get("h"),
        start=float(raw.get("start", 0.0)),
        z=int(raw.get("z", 1)),
    )


_DIAGRAM_BUILDERS = {
    "architecture": build_architecture,
    "component": build_component,
    "sequence": build_sequence,
    "dataflow": build_dataflow,
    "class": build_class,
}


def load_scene(source: dict[str, Any] | str | Path) -> Canvas:
    """Load and validate a paintvid scene dict or JSON file into a :class:`pv_anim.Canvas`."""
    if isinstance(source, (str, Path)):
        path = Path(source)
        base_dir = path.parent
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise SceneValidationError(f"{path.name}:{exc.lineno}", f"invalid JSON: {exc.msg}") from exc
    else:
        base_dir = Path.cwd()
        data = source

    root = _require_dict(data, "scene")
    c_spec = _require_dict(root.get("canvas", {}), "scene.canvas")
    canvas = Canvas(
        width=int(c_spec.get("width", 1280)),
        height=int(c_spec.get("height", 720)),
        background=c_spec.get("background", "#0f172a"),
        fps=float(c_spec.get("fps", 30.0)),
        duration=float(c_spec.get("duration", 5.0)),
    )

    nodes: dict[str, DiagramNode] = {}
    edges_by_id: dict[str, Arrow] = {}
    if "diagram" in root:
        d_spec = _require_dict(root["diagram"], "scene.diagram")
        dtype = str(d_spec.get("type", "architecture")).lower()
        builder = _DIAGRAM_BUILDERS.get(dtype)
        if builder is None:
            raise SceneValidationError("scene.diagram.type", f"unknown diagram type {dtype!r}")
        _, nodes, arrows = builder(d_spec, canvas=canvas)
        raw_edges = d_spec.get("messages" if dtype == "sequence" else "edges", [])
        for idx, (raw_e, arr) in enumerate(zip(raw_edges, arrows, strict=False)):
            eid = str(raw_e.get("id", f"{raw_e.get('from')}->{raw_e.get('to')}"))
            edges_by_id[eid] = arr
            edges_by_id[f"#{idx}"] = arr

    for idx, raw_shape in enumerate(_require_list(root.get("shapes", []), "scene.shapes")):
        loc = f"scene.shapes[{idx}]"
        s_dict = _require_dict(raw_shape, loc)
        shape = _build_shape(s_dict, loc, base_dir)
        _apply_anim(shape, s_dict, loc)
        canvas.add(shape)

    for idx, raw_sp in enumerate(_require_list(root.get("sprites", []), "scene.sprites")):
        loc = f"scene.sprites[{idx}]"
        sp_dict = _require_dict(raw_sp, loc)
        sp_shape = _build_sprite(sp_dict, loc, base_dir)
        _apply_anim(sp_shape, sp_dict, loc)
        canvas.add(sp_shape)

    if "story" in root:
        steps = _require_list(root["story"], "scene.story")
        story = Story(canvas)
        for idx, raw_step in enumerate(steps):
            loc = f"scene.story[{idx}]"
            st = _require_dict(raw_step, loc)
            action = str(st.get("action", "")).lower()
            if action == "step":
                focus_id = st.get("focus")
                focus_node = None
                if focus_id is not None:
                    if str(focus_id) not in nodes:
                        raise SceneValidationError(f"{loc}.focus", f"unknown node id {focus_id!r}")
                    focus_node = nodes[str(focus_id)]
                story.step(
                    focus=focus_node,
                    note=st.get("note"),
                    dur=float(st.get("dur", 1.5)),
                    zoom=bool(st.get("zoom", True)),
                    dim_others=bool(st.get("dim_others", True)),
                    dim=float(st.get("dim", 0.32)),
                )
            elif action == "link":
                if "edge" in st:
                    eid = str(st["edge"])
                    if eid not in edges_by_id:
                        raise SceneValidationError(f"{loc}.edge", f"unknown edge id {eid!r}")
                    story.link(
                        edges_by_id[eid],
                        grow=float(st.get("grow", 1.0)),
                        packet=bool(st.get("packet", False)),
                    )
                else:
                    src = str(st.get("from", ""))
                    dst = str(st.get("to", ""))
                    if src not in nodes or dst not in nodes:
                        raise SceneValidationError(loc, f"unknown link nodes ({src!r}, {dst!r})")
                    story.link(
                        nodes[src],
                        nodes[dst],
                        grow=float(st.get("grow", 1.0)),
                        packet=bool(st.get("packet", False)),
                        label=st.get("label"),
                    )
            elif action == "zoom":
                tid = st.get("target")
                target = None
                if tid is not None and tid != "reset":
                    if str(tid) not in nodes:
                        raise SceneValidationError(f"{loc}.target", f"unknown node id {tid!r}")
                    target = nodes[str(tid)]
                story.zoom(target, dur=float(st.get("dur", 0.8)), zoom_level=st.get("zoom"))
            elif action == "caption":
                if "text" not in st:
                    raise SceneValidationError(loc, "caption step requires 'text'")
                story.caption(str(st["text"]), dur=float(st.get("dur", 1.5)))
            else:
                raise SceneValidationError(loc, f"unknown story action {action!r}")
        story.build()

    return canvas
