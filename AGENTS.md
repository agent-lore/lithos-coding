# AGENTS.md — lithos-coding

## What this is

A standalone Python package giving coding agents (Claude, Codex) first-class access to a [Lithos](https://github.com/agent-lore/lithos) knowledge base. One binary, multiple subcommands:

- **MCP server** (default invocation, stdio transport) wrapping five Lithos operations: `get_implementation_context`, `get_architecture_decisions`, `write_adr`, `log_finding`, `report_contradiction`.
- **Ad-hoc launcher** (`lithos-coding launch claude|codex [task]`) that handles env-var injection, task lookup, optional task creation, pre-launch agent registration.
- **Skills installer** and **doctor** subcommands.

The package is **standalone** — no `lithos-loom` dependency. It pairs naturally with Loom but is fully usable for hand-driven Claude/Codex sessions on its own.

## Non-obvious things to know

- **Single console entry point** (`lithos-coding`) with subcommands. There is no `claude-lithos` / `codex-lithos` binary — the agent is selected via `launch <agent>` and the agent ID flows through `AGENT_TABLE` in `launcher.py` (FR-7.1's source of truth). Adding a new agent (e.g. `gemini`, `aider`) is a one-line addition there.
- **Identity flow:** `LITHOS_URL` is static (shell rc); `LITHOS_AGENT_ID` is hardcoded by the launcher dispatch (never set by user); `LITHOS_TASK_ID` / `LITHOS_PRD_ID` are per-session (set by launcher or by Loom). The MCP server reads all four on each tool call.
- **stdio-only transport.** The MCP server is launched per-session by the coding agent and dies with it. Service mode (HTTP, container) was considered and rejected — see the conversation history; the env-var-per-call identity model breaks for a long-running service.
- **`write_adr` project tag derivation:** when `LITHOS_PRD_ID` is set, the server reads the PRD doc and copies any `project:*` tag onto the new ADR; resolution failures must not fail the write (warn and proceed without project tag).
- **Conveyor context-budget rule** is mandatory content in the shipped skill files (`CLAUDE-LITHOS.md`, `AGENTS-LITHOS.md`): "after any tool returns, the very next token must be another tool call, not narration."

## Specification

Full FR-level spec lives at [`docs/requirements.md`](docs/requirements.md). Read it before changing FR-1 through FR-7 behaviours; it is the source of truth.

The Lithos MCP surface this package wraps is documented at `/home/dns/projects/lithos/code/lithos/docs/SPECIFICATION.md` §3.2, §4, §5.1, §5.4, §5.6, §10.

## Pre-merge checks (mandatory)

```bash
make check
```

Runs:

- `ruff check` + `ruff format --check` (style + lint)
- `pyright` (strict typecheck)
- `pytest` (unit + integration; HTTP mocking via `respx`)

All three must pass. CI runs the same on every PR.

When changing any of the five MCP tools, add or update the corresponding test using `respx` to mock Lithos. When changing the launcher, exercise the `AGENT_TABLE` and the agent-CLI exec path with subprocess fixtures.
