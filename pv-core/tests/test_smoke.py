"""Smoke tests for Phase 0 workspace scaffold."""

import pv_core


def test_pv_core_imports() -> None:
    assert pv_core.__version__ == "0.1.0"
