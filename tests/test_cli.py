"""Smoke tests for the CLI dispatcher.

These are scaffolding-level tests — they confirm the Typer app is wired
correctly, subcommands are registered, and the agent dispatch table holds
the values FR-7.1 specifies. Real behaviour tests land alongside the
implementation of each FR.
"""

from __future__ import annotations

from typer.testing import CliRunner

from lithos_coding.cli import app
from lithos_coding.launcher import AGENT_TABLE

runner = CliRunner()


def test_help_lists_subcommands() -> None:
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    for sub in ("serve", "launch", "install-skills", "doctor"):
        assert sub in result.stdout


def test_launch_help_lists_agents() -> None:
    result = runner.invoke(app, ["launch", "--help"])
    assert result.exit_code == 0
    for agent in AGENT_TABLE:
        assert agent in result.stdout


def test_agent_table_holds_expected_identity_mapping() -> None:
    """FR-7.1 — the dispatch table is the source of truth for agent identity."""
    assert AGENT_TABLE["claude"].agent_id == "claude-code"
    assert AGENT_TABLE["claude"].cli_binary == "claude"
    assert AGENT_TABLE["codex"].agent_id == "codex"
    assert AGENT_TABLE["codex"].cli_binary == "codex"
