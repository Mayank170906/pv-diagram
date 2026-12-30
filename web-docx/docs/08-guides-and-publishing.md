# Guides: Testing, Building & Publishing

## 1. Daily Workspace Commands

```bash
# Install/sync all 7 members + dev tools
uv sync --all-packages

# Run all 35 tests (including dependency import-lint)
uv run pytest

# Lint with ruff
uv run ruff check .

# Run individual demos
uv run python demos/core_poster.py
uv run python demos/anim_motion.py
uv run python demos/frames_flipbook.py
uv run python demos/diagram_arch.py
uv run python demos/story_arch.py
uv run python -m pv_dsl templates/architecture.json demos/out/dsl_arch.mp4
```

## 2. Building Wheels & Sdists

Build any individual package:
```bash
uv build --package pv-core --out-dir dist/pv-core
```

Build all 7 packages via `Makefile`:
```bash
make build-all
```

Every package outputs both `.whl` and `.tar.gz` under `dist/<package>/`.

## 3. Publishing Order (Manual)

Because later packages depend on earlier ones, always publish in strict dependency order:

1. `pv-core`
2. `pv-anim` and `pv-frames`
3. `pv-render`
4. `pv-diagram`
5. `pv-focus`
6. `pv-dsl`

```bash
# Example for pv-core
uv build --package pv-core --out-dir dist/pv-core
uv publish dist/pv-core/* --token "$PYPI_API_TOKEN"
```

## 4. Strict Dependency Graph Verification

`tests/test_import_lint.py` parses the AST of every `.py` file in every member package and fails pytest if any package imports an upward or sideways `pv_*` sibling.
