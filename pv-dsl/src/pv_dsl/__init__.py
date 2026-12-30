"""pv-dsl: declarative JSON scene loader and CLI for paintvid."""

from pv_dsl.loader import SceneValidationError, load_scene

__version__ = "0.1.0"

__all__ = [
    "SceneValidationError",
    "__version__",
    "load_scene",
]
