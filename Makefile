.PHONY: sync test lint demo-core demo-anim demo-frames demo-diagram demo-focus demo-dsl build-core build-all

sync:
	uv sync --all-packages

test:
	uv run pytest

lint:
	uv run ruff check .

demo-core:
	uv run python demos/core_poster.py

demo-anim:
	uv run python demos/anim_motion.py

demo-frames:
	uv run python demos/frames_flipbook.py

demo-diagram:
	uv run python demos/diagram_arch.py

demo-focus:
	uv run python demos/story_arch.py

demo-dsl:
	uv run python -m pv_dsl templates/architecture.json demos/out/dsl_arch.mp4

build-core:
	uv build --package pv-core --out-dir dist/pv-core

build-anim:
	uv build --package pv-anim --out-dir dist/pv-anim

build-frames:
	uv build --package pv-frames --out-dir dist/pv-frames

build-render:
	uv build --package pv-render --out-dir dist/pv-render

build-diagram:
	uv build --package pv-diagram --out-dir dist/pv-diagram

build-focus:
	uv build --package pv-focus --out-dir dist/pv-focus

build-dsl:
	uv build --package pv-dsl --out-dir dist/pv-dsl

build-all: build-core build-anim build-frames build-render build-diagram build-focus build-dsl
