"""Shared pytest configuration for suite markers and the live-test gate."""

import os
from pathlib import Path

import pytest

LIVE_TESTS_FLAG = "JARVIS_LIVE_TESTS"
SUITE_MARKERS = frozenset({"unit", "integration", "live"})


def pytest_collection_modifyitems(config: pytest.Config, items: list[pytest.Item]) -> None:
    live_enabled = os.environ.get(LIVE_TESTS_FLAG) == "1"
    skip_live = pytest.mark.skip(reason="live tests require JARVIS_LIVE_TESTS=1")
    for item in items:
        suite = _suite_name(item.path)
        if suite in SUITE_MARKERS:
            item.add_marker(getattr(pytest.mark, suite))
        if suite == "live" and not live_enabled:
            item.add_marker(skip_live)


def _suite_name(path: Path) -> str | None:
    parts = path.parts
    try:
        tests_index = parts.index("tests")
    except ValueError:
        return None
    if tests_index + 1 >= len(parts):
        return None
    return parts[tests_index + 1]
