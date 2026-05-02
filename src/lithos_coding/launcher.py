"""Ad-hoc launcher dispatcher (FR-7).

The single dispatch table is the source of truth: the user never sets
``LITHOS_AGENT_ID`` themselves; the launcher subcommand they invoke
(``launch claude`` / ``launch codex``) maps to the right value here.

Adding a new agent (e.g. ``gemini``, ``aider``) is a single-line addition
to :data:`AGENT_TABLE`.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AgentSpec:
    """Mapping of a launch verb to the env value and CLI binary it implies."""

    agent_id: str
    cli_binary: str


# FR-7.1 — single dispatch table, source of truth for agent identity.
AGENT_TABLE: dict[str, AgentSpec] = {
    "claude": AgentSpec(agent_id="claude-code", cli_binary="claude"),
    "codex": AgentSpec(agent_id="codex", cli_binary="codex"),
}


def launch(
    agent: str,
    task: str | None = None,
    *,
    new_title: str | None = None,
    list_tasks: bool = False,
    resume: bool = False,
    task_id: str | None = None,
    no_prompt: bool = False,
) -> None:
    """Resolve a task, set env vars, and ``exec`` the agent CLI (FR-7.2 / FR-7.3).

    Stub — see docs/requirements.md FR-7 for full behaviour spec.
    """
    if agent not in AGENT_TABLE:
        supported = ", ".join(sorted(AGENT_TABLE))
        raise ValueError(
            f"Unsupported agent {agent!r}. Supported agents: {supported}. "
            "Adding a new agent is a single-line addition to AGENT_TABLE."
        )
    raise NotImplementedError(
        "launcher.launch — implement per docs/requirements.md FR-7"
    )
