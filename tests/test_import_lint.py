"""Enforce the strict paintvid package dependency graph."""

from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

ALLOWED_DEPS: dict[str, set[str]] = {
    "pv_core": set(),
    "pv_anim": {"pv_core"},
    "pv_frames": {"pv_core"},
    "pv_render": {"pv_core", "pv_anim", "pv_frames"},
    "pv_diagram": {"pv_core", "pv_anim"},
    "pv_focus": {"pv_diagram", "pv_anim"},
    "pv_dsl": {"pv_core", "pv_anim", "pv_frames", "pv_render", "pv_diagram", "pv_focus"},
}

ALL_PV_PACKAGES = set(ALLOWED_DEPS)


def _imports_in_file(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                found.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module.split(".")[0])
    return found


def test_dependency_graph_is_respected() -> None:
    violations: list[str] = []
    for pkg, allowed in ALLOWED_DEPS.items():
        pkg_dir = ROOT / pkg.replace("_", "-") / "src" / pkg
        assert pkg_dir.is_dir(), f"Missing package source dir: {pkg_dir}"
        for py_file in pkg_dir.rglob("*.py"):
            imported_pv = _imports_in_file(py_file) & ALL_PV_PACKAGES
            disallowed = imported_pv - allowed - {pkg}
            if disallowed:
                rel = py_file.relative_to(ROOT)
                violations.append(f"{rel}: disallowed imports {sorted(disallowed)}")

    assert not violations, "Dependency graph violations:\n" + "\n".join(violations)
