"""Shared pytest fixtures for lithos-coding."""

from __future__ import annotations

import pytest


@pytest.fixture(autouse=True)
def clean_lithos_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """Clear ``LITHOS_*`` env vars so a developer's shell cannot leak into tests.

    Tests that need a specific env should set vars explicitly via ``monkeypatch``
    inside the test body.
    """
    for var in ("LITHOS_URL", "LITHOS_TASK_ID", "LITHOS_AGENT_ID", "LITHOS_PRD_ID"):
        monkeypatch.delenv(var, raising=False)
