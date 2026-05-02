# lithos-coding

MCP server, ad-hoc launcher, and skill files giving coding agents (Claude, Codex) first-class access to a [Lithos](https://github.com/agent-lore/lithos) knowledge base.

The package wraps the raw Lithos MCP tool surface with five high-level operations tuned for the coding workflow, and bundles ready-to-use skill files for Claude (`CLAUDE-LITHOS.md`) and Codex (`AGENTS-LITHOS.md`).

It is **standalone** — usable without any orchestrator. It pairs naturally with the Lithos Loom orchestrator but has no dependency on it.

## What it gives you

Five MCP tools your coding agent can call:

| Tool | Purpose |
|------|---------|
| `get_implementation_context(feature)` | Pull related PRDs, ADRs, and prior decisions for the feature you're implementing. |
| `get_architecture_decisions(topic)` | Look up matching ADRs before you commit to a design. |
| `write_adr(title, decision, rationale)` | Record a design decision with correct provenance. |
| `log_finding(summary)` | Post structured progress notes to the active task. |
| `report_contradiction(doc_id, description)` | Flag a contradiction with existing knowledge for human review. |

Plus an ad-hoc launcher (`lithos-coding launch claude|codex`) that handles env-var injection, task lookup, optional task creation, and pre-launch agent registration so you can run KB-aware coding sessions without remembering which env var controls which thing.

## Status

Skeleton — the package is scaffolded, the spec is in [`docs/requirements.md`](docs/requirements.md), and the implementation has not landed yet. Tracking issues will be filed as work begins.

## Requirements

- Python 3.12
- [`uv`](https://docs.astral.sh/uv/) (recommended) or `pipx`
- A reachable Lithos server at `LITHOS_URL` (HTTP or SSE transport)
- Lithos with `task.metadata` support (`agent-lore/lithos#215` or later)
- `claude` CLI and/or `codex` CLI installed and authenticated, depending on which agents you use

## Install

```bash
uv tool install lithos-coding
```

This puts a `lithos-coding` shim on `~/.local/bin/`. Upgrade later via `uv tool upgrade lithos-coding`.

Non-`uv` users can install via `pipx install lithos-coding` instead.

## Quick start

### 1. Install skill files into your Claude / Codex config dir

```bash
lithos-coding install-skills --target ~/.claude-lithos/
lithos-coding install-skills --target ~/.codex-lithos/
```

This copies `CLAUDE-LITHOS.md` / `AGENTS-LITHOS.md` and a starter MCP-server registration into the target dir.

### 2. Set `LITHOS_URL` once in your shell rc

```bash
# ~/.zshrc or ~/.bashrc
export LITHOS_URL=http://localhost:8765
```

### 3. Run a health check

```bash
lithos-coding doctor
```

Confirms `LITHOS_URL` reachability, agent CLI presence, and skill-file installation.

### 4. Add convenience aliases (optional)

```bash
# ~/.zshrc or ~/.bashrc
alias cdl='lithos-coding launch claude'
alias cdx='lithos-coding launch codex'
```

The package does not ship these — the user picks names that fit their muscle memory.

## Usage

### Ad-hoc Claude session, no formal task

```bash
lithos-coding launch claude
```

KB-aware Claude with `get_implementation_context`, `get_architecture_decisions`, and `write_adr` available. `log_finding` returns a clear missing-task error.

### Resume a known task

```bash
lithos-coding launch claude <task-uuid-or-title-fragment>
```

The launcher resolves the argument (UUID match first, else fuzzy title match against open tasks tagged `interactive`), reads `task.metadata.prd_id` if present, sets the env vars, and launches Claude.

### Create a fresh task and launch

```bash
lithos-coding launch claude --new "explore SSE backpressure"
```

Creates a Lithos task tagged `interactive`, sets the env, posts a `[Started]` finding, and launches. On exit, prompts whether to mark the task complete or leave it open.

### From inside Lithos Loom

The orchestrator sets `LITHOS_URL`, `LITHOS_TASK_ID`, `LITHOS_AGENT_ID`, and `LITHOS_PRD_ID` itself before launching the coding agent — your `story-implement` plugin does not need to call `lithos-coding launch`. The launcher exists for ad-hoc use; the MCP server is what Loom-driven Claude sessions reach.

## How identity flows

| Variable | Set by | When |
|----------|--------|------|
| `LITHOS_URL` | Your shell rc | Once per machine. |
| `LITHOS_AGENT_ID` | The launcher (or Loom) | Per session. The launcher hardcodes `claude-code` / `codex` per the dispatch table; you never set this manually. |
| `LITHOS_TASK_ID` | The launcher (or Loom) | Per session. |
| `LITHOS_PRD_ID` | The launcher (or Loom) | Per session, resolved from `task.metadata.prd_id` if present. |

The MCP server reads these env vars on each tool call and forwards them to Lithos with correct attribution.

## Configuration

The MCP server is configured **entirely by environment variables** — no config file. The launcher subcommands may optionally read `~/.config/lithos-coding/launcher.toml` for *launcher-only* defaults like `LITHOS_URL` and per-agent config-dir paths, but that file does not affect the MCP server itself.

## Subcommands

| Command | Purpose |
|---------|---------|
| `lithos-coding` (no args) | Run as the stdio MCP server. This is what Claude/Codex spawn. |
| `lithos-coding serve` | Explicit alias of the no-subcommand form. |
| `lithos-coding launch claude [task]` | Launch Claude with Lithos context. |
| `lithos-coding launch codex [task]` | Launch Codex with Lithos context. |
| `lithos-coding install-skills --target <dir>` | Copy bundled skill files and a starter settings file into the target dir. |
| `lithos-coding doctor` | Check `LITHOS_URL` reachability, agent CLI presence, and skill-file installation. |

## MCP server registration

In `~/.claude-lithos/settings.json`:

```json
{
  "mcpServers": {
    "lithos-coding": {
      "command": "uvx",
      "args": ["lithos-coding"]
    }
  }
}
```

The `command` is `uvx lithos-coding` rather than `lithos-coding` directly so the registration works regardless of whether `uv tool install` has been run — `uvx` resolves through its own cache.

Equivalent shape for `~/.codex-lithos/config.toml`.

## Project layout

```
lithos-coding/
├── pyproject.toml
├── Makefile                       # install / fmt / lint / typecheck / test / check
├── .python-version                # 3.12
├── .github/workflows/ci.yml
├── src/
│   └── lithos_coding/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli.py                 # Typer dispatcher (entry point)
│       ├── server.py              # FastMCP server (FR-1)
│       ├── launcher.py            # launch dispatcher (FR-7)
│       ├── errors.py              # exception hierarchy
│       ├── py.typed
│       └── skills/                # CLAUDE-LITHOS.md, AGENTS-LITHOS.md (shipped in wheel)
├── tests/
│   ├── conftest.py                # clean LITHOS_* env per test
│   └── test_cli.py                # CLI smoke
└── docs/
    └── requirements.md            # full functional spec
```

## Development

```bash
uv sync          # create the venv and install deps
make check       # ruff + pyright + pytest
```

## Specification

The full functional and non-functional spec lives in [`docs/requirements.md`](docs/requirements.md), which references the Lithos specification at `https://github.com/agent-lore/lithos/blob/main/docs/SPECIFICATION.md` for the underlying tool contracts.

## License

MIT — see [LICENSE](LICENSE).
