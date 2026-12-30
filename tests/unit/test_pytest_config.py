"""Unit tests for pytest markers, default collection, and the live-test gate."""

import os
import subprocess
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def test_pytest_markers_include_unit_integration_and_live() -> None:
    config = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    markers = config["tool"]["pytest"]["ini_options"]["markers"]
    marker_names = {entry.split(":", maxsplit=1)[0] for entry in markers}

    assert marker_names == {"unit", "integration", "live"}


def test_default_pytest_paths_exclude_the_live_suite() -> None:
    config = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    testpaths = config["tool"]["pytest"]["ini_options"]["testpaths"]

    assert "tests/unit" in testpaths
    assert "tests/live" not in testpaths


def test_live_suite_is_skipped_without_the_opt_in_flag() -> None:
    env = os.environ.copy()
    env.pop("JARVIS_LIVE_TESTS", None)
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/live", "-q"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    output = result.stdout + result.stderr
    assert result.returncode == 0
    assert "skipped" in output
    assert "passed" not in output


def test_live_suite_runs_when_the_opt_in_flag_is_set() -> None:
    env = os.environ.copy()
    env["JARVIS_LIVE_TESTS"] = "1"
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "tests/live", "-q"],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )

    output = result.stdout + result.stderr
    assert result.returncode == 0
    assert "passed" in output
    assert "skipped" not in output
