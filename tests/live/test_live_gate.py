"""Sentinel for the opt-in live suite. Real provider smokes arrive in later steps."""

import os

import pytest


@pytest.mark.live
def test_live_suite_runs_only_after_explicit_opt_in() -> None:
    assert os.environ.get("JARVIS_LIVE_TESTS") == "1"
