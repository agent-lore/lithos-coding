# lithos-coding — Requirements

> **Standalone build spec.** This document is self-sufficient for building `lithos-coding` without reference to any Lithos Loom documentation. The package has no Loom dependency by design.

## Prerequisites

This package wraps a subset of the Lithos MCP surface. Anyone implementing it must read the Lithos specification at `/home/dns/projects/lithos/code/lithos/docs/SPECIFICATION.md`, specifically:

- **§4 Agent Identity** — auto-registration semantics (`lithos_agent_register`, free-form agent IDs, the `unknown` type fallback)
- **§5.1 Knowledge Operations** — `lithos_write` (used by `write_adr`) and `lithos_search` (used by `get_architecture_decisions`)
- **§5.4 Coordination Operations** — `lithos_finding_post` (used by `log_finding`)
- **§5.6 LCMA Operations** — `lithos_retrieve` (used by `get_implementation_context`) and `lithos_edge_upsert` (used by `report_contradiction`)
- **§3.2 Knowledge File Format** — frontmatter shape for ADRs written by `write_adr` (path, note_type, derived_from_ids, source_task, tags)
- **§10 Error Handling** — the `{ status: "error", code, message }` envelope shape that wrapper tools must surface to coding agents as informative errors

Runtime requirements:

- A reachable Lithos server at `LITHOS_URL` (HTTP or SSE transport)
- The Lithos server must support `task.metadata` (added in `agent-lore/lithos#215`)
- Python 3.12+, `uv` for development, `uvx` for end-user installation

## Overview

`lithos-coding` is a standalone MCP server that gives coding agents (Claude, Codex) first-class access to the Lithos knowledge base during implementation work. It wraps the raw Lithos MCP tool surface with 5 high-level operations tuned for the coding workflow, and ships with ready-to-use skill files for Claude and Codex.

**Repository:** standalone GitHub repo (e.g. `github.com/<org>/lithos-coding`)
**Distribution:** PyPI package, installable via `uvx lithos-coding`
**Language:** Python

## Design Constraints

- Project `CLAUDE.md` and `AGENTS.md` files in target repos must remain **free of Lithos details** — no MCP URLs, no tool names, no orchestrator references
- All Lithos integration lives in **user-level config** (`~/.claude-lithos/`, `~/.codex-lithos/`) and the skill files shipped with this package
- The package must be usable **independently of the Lithos Loom orchestrator** — anyone with Lithos + Claude/Codex can use it
- The **MCP server itself** is configured entirely via environment variables — the server has no config file. The launcher binaries (`claude-lithos`, `codex-lithos`; see FR-7) may optionally read `~/.config/lithos-coding/launcher.toml` for *launcher-only* defaults like `LITHOS_URL` and `claude_config_dir`. That file does not affect the MCP server's runtime behaviour.

---

## Functional Requirements

### FR-1: MCP Server

The package must expose a FastMCP-compatible MCP server with the following tools:

#### FR-1.1: `get_implementation_context`
- **Input:** `feature: str` — description of the feature being implemented
- **Behaviour:** Calls `lithos_retrieve(query=feature, task_id=LITHOS_TASK_ID, agent_id=LITHOS_AGENT_ID)` and formats the results as implementation-ready context
- **Output:** Formatted markdown with relevant PRDs, ADRs, prior decisions, and related code patterns
- **Purpose:** Replaces the need for coding agents to know the Lithos retrieve API

#### FR-1.2: `get_architecture_decisions`
- **Input:** `topic: str` — topic or component to look up
- **Behaviour:** Calls `lithos_search(query=topic, path_prefix="architecture/")` and returns matching ADRs
- **Output:** List of relevant ADRs with title, summary, and key decision
- **Purpose:** Lets coding agents check existing design decisions before implementing

#### FR-1.3: `write_adr`
- **Input:** `title: str`, `decision: str`, `rationale: str`, optional `alternatives: str`
- **Behaviour:** Writes a structured ADR to Lithos with:
  - `path: architecture/`
  - `note_type: concept`
  - `agent: LITHOS_AGENT_ID`
  - `source_task: LITHOS_TASK_ID`
  - `derived_from_ids: [LITHOS_PRD_ID]` (if set)
  - `tags: [adr, <project_tag>]` where `<project_tag>` is resolved as follows: if `LITHOS_PRD_ID` is set, call `lithos_read(id=LITHOS_PRD_ID)` and copy any tag matching `^project:` from the PRD's frontmatter. If no PRD ID is set, or the PRD has no `project:` tag, omit the project tag entirely (the ADR is still tagged `adr`). Resolution failures (Lithos unreachable, PRD doc missing) must not fail the ADR write — log a warning and write without the project tag.
  - `namespace`: omit explicitly so Lithos derives it from path (`architecture/foo.md` → `architecture`); ADRs are not project-namespaced by default.
- **Output:** Lithos document ID of the created ADR
- **Purpose:** Ensures ADRs are written with correct provenance and metadata without the agent needing to know the Lithos write API

#### FR-1.4: `log_finding`
- **Input:** `summary: str`, optional `knowledge_id: str`
- **Behaviour:** Calls `lithos_finding_post(task_id=LITHOS_TASK_ID, agent=LITHOS_AGENT_ID, summary=summary, knowledge_id=knowledge_id)`
- **Output:** Finding ID
- **Purpose:** Lets coding agents post structured progress notes to the active task

#### FR-1.5: `report_contradiction`
- **Input:** `doc_id: str`, `description: str`
- **Behaviour:** Calls `lithos_edge_upsert(from_id=<new or current doc>, to_id=doc_id, type="contradicts", namespace=<project>, provenance_actor=LITHOS_AGENT_ID, evidence={"description": description})`
- **Output:** Edge ID
- **Purpose:** Surfaces contradictions with existing knowledge for human review rather than silently overwriting

### FR-2: Environment Variable Configuration

The server must read all runtime configuration from environment variables:

| Variable | Required | Description |
|----------|----------|-------------|
| `LITHOS_URL` | Yes | Base URL of the Lithos MCP/HTTP server |
| `LITHOS_TASK_ID` | No | Active task ID — injected by orchestrator; enables task-linked writes |
| `LITHOS_AGENT_ID` | No | Agent identity string (e.g. `claude-code`, `codex`); defaults to `claude-code` |
| `LITHOS_PRD_ID` | No | Active PRD document ID — used as `derived_from_ids` in `write_adr` |

If `LITHOS_TASK_ID` is not set, `log_finding` must return a clear error rather than silently failing.

### FR-3: Agent Registration

On startup, the server must call `lithos_agent_register` for the agent identity specified in `LITHOS_AGENT_ID`. Supported identities and their display names:

| LITHOS_AGENT_ID | Display Name | Type |
|-----------------|--------------|------|
| `claude-code` | Claude Code | `claude` |
| `codex` | OpenAI Codex | `codex` |

Unrecognised values must be registered with type `unknown` and the raw value as display name.

### FR-4: Skill Files for Claude

The package must ship a skill/instruction file for Claude at `skills/CLAUDE-LITHOS.md`. This file:
- Describes when and how to use each of the 5 MCP tools
- Does **not** mention Lithos URLs, task IDs, or orchestrator details (those come from env vars)
- Is written to be included in `~/.claude-lithos/` as a system prompt addition or CLAUDE.md equivalent
- Covers: before-implementation context lookup, after-implementation ADR writing, contradiction reporting

Example structure:
```markdown
## Lithos Knowledge Base
You have access to a Lithos knowledge base via MCP tools.

### Before implementing any feature
1. Call `get_implementation_context` with the feature description
2. Call `get_architecture_decisions` for the main component you are modifying
3. Review returned ADRs and prior decisions before writing code

### After implementing
1. Call `write_adr` documenting your key design decision and rationale
2. If your implementation contradicts an existing document, call `report_contradiction`
3. Call `log_finding` with a brief summary of what was implemented

### During implementation
- Call `log_finding` when you discover something unexpected or noteworthy

### Tool-call discipline (CRITICAL)
- **After any tool or sub-skill returns, the very next token you emit must be another tool call, not narration.** This rule prevents context bloat and keeps responses cheap. Save commentary for the final user-facing summary.
- Prefer one focused tool call over a chain of speculative ones.
- Treat `get_implementation_context` and `get_architecture_decisions` as cheap reads — call them whenever a question of "is there prior art?" arises, do not guess from training data.
- Treat `write_adr` as expensive — only call it once per genuine design decision, never for trivial choices.
- If a tool returns an error envelope (`{status: "error", code, message}`), surface the `code` and `message` to the user verbatim — do not retry blindly.
```

The `Tool-call discipline` block above is mandatory content (not example) — it encodes the conveyor-style context-budget rule that keeps agent runs cheap and predictable.

### FR-5: Skill Files for Codex

The package must ship an equivalent skill file at `skills/AGENTS-LITHOS.md` following the same structure as FR-4 but using Codex/AGENTS.md conventions. The mandatory `Tool-call discipline` block from FR-4 must appear verbatim (modulo Codex-specific terminology); the conveyor-style rule applies to both agents.

### FR-6: Setup Documentation

The package declares **one** console entry point — `lithos-coding` — with subcommands per FR-7.6. The package must include a `README.md` covering:

- **Recommended install:** `uv tool install lithos-coding` (puts a `lithos-coding` shim on `~/.local/bin/`, persistent across shells, easy upgrade via `uv tool upgrade`).
- **Alternative install for non-`uv` users:** `pipx install lithos-coding`.
- **MCP server registration in `~/.claude-lithos/settings.json`:** the `command` should be `uvx lithos-coding` (not `lithos-coding` directly) so the registration works whether or not the user has done `uv tool install` — `uvx` resolves through its own cache.
- **Codex registration in `~/.codex-lithos/config.toml`:** equivalent shape using the same `uvx lithos-coding` invocation.
- **Skill file installation:** `lithos-coding install-skills --target ~/.claude-lithos/` (and equivalent for Codex), which copies `CLAUDE-LITHOS.md` / `AGENTS-LITHOS.md` and a starter `settings.json` / `config.toml`.
- **Recommended shell aliases:** users should add convenience aliases to their shell rc, e.g.:
  ```bash
  alias cdl='lithos-coding launch claude'
  alias cdx='lithos-coding launch codex'
  ```
  The package does not ship these — letting users pick names that fit their muscle memory.
- **Health check:** `lithos-coding doctor` to verify `LITHOS_URL` reachability, agent CLI presence, and skill-file installation before first use.
- **Environment variables reference:** `LITHOS_URL`, `LITHOS_TASK_ID`, `LITHOS_AGENT_ID`, `LITHOS_PRD_ID` — what each does and who is expected to set it (caller, launcher, orchestrator).
- **Usage with and without the Lithos Loom orchestrator:** show a Loom-driven invocation (Loom sets all four env vars before spawning Claude) and an ad-hoc invocation (user runs `cdl my-task` and the launcher sets the env vars for them).

### FR-7: Ad-hoc Launcher (Subcommand of `lithos-coding`)

For ad-hoc Claude / Codex sessions outside Loom, the package's binary `lithos-coding` exposes a `launch` subcommand that wraps the underlying coding-agent CLI and injects the right env-var context. The user does not have to remember which env var controls which thing.

The package declares **one** console entry point — `lithos-coding` — with subcommands. There is no separate `claude-lithos` / `codex-lithos` binary; the agent is selected as a positional argument to `launch`.

#### FR-7.1: Agent identity is fixed by subcommand dispatch

The launcher resolves agent identity via a single dispatch table; the user never sets `LITHOS_AGENT_ID` themselves.

| `launch` argument | `LITHOS_AGENT_ID` set | Underlying CLI invoked |
|-------------------|------------------------|------------------------|
| `claude` | `claude-code` | `claude` |
| `codex` | `codex` | `codex` |

The dispatch table is the source of truth; adding a new agent (e.g. `gemini`, `aider`) is a single-line addition. Calling `launch <unknown>` exits with a clear error listing supported agents.

This avoids the failure mode where a global `export LITHOS_AGENT_ID=...` in shell rc misattributes writes whenever the user invokes a different CLI.

#### FR-7.2: Three usage modes

All modes go through `lithos-coding launch <agent>`. Examples below use `claude` for brevity; the same forms work with `codex` or any future supported agent.

| Mode | Command | Behaviour |
|------|---------|-----------|
| A — exploratory, no task | `lithos-coding launch claude` | Launch Claude with `LITHOS_URL` from env / config and the dispatched `LITHOS_AGENT_ID`. `LITHOS_TASK_ID` and `LITHOS_PRD_ID` are not set. `log_finding` returns its documented missing-task-id error per FR-2; other tools work. |
| B — resume by ID or title fragment | `lithos-coding launch claude <id-or-fragment>` | Resolve the argument: exact UUID match first, else fuzzy match against the title of open tasks tagged `interactive` or any task in `lithos_task_list(agent=<creating agent>)`. Set `LITHOS_TASK_ID`. Read `task.metadata.prd_id` if present and set `LITHOS_PRD_ID`. Launch Claude. |
| C — fresh task | `lithos-coding launch claude --new "<title>"` | Call `lithos_task_create(title=<title>, tags=["interactive"], agent=<dispatched LITHOS_AGENT_ID>)`. Set `LITHOS_TASK_ID` from the returned ID. Post a `[Started] interactive session` finding. Launch Claude. |

Auxiliary flags (work with any agent):

- `--list` — list recently-active open tasks tagged `interactive` and exit (no agent launch)
- `--resume` — pick the most recent open task tagged `interactive` and launch in Mode B
- `--task-id <id>` — explicit-ID variant for scripts that already have a UUID

Recommended user aliases (documented in README per FR-6, not shipped in the package):

```bash
alias cdl='lithos-coding launch claude'
alias cdx='lithos-coding launch codex'
```

These give the user a short interactive form (`cdl my-task`) without the package author preempting the alias name.

#### FR-7.3: Session lifecycle

- The launcher must `exec` (or its language equivalent) the underlying CLI so signals are delivered correctly and the launcher does not need to stay resident
- For Mode C, on session exit the launcher must prompt: `Mark task complete? [y/N/cancel]`. `y` calls `lithos_task_complete`; `N` leaves the task open for resumption; `cancel` calls `lithos_task_cancel`. Skip the prompt if `--no-prompt` was passed (useful for scripts).
- For Modes A and B, no task transitions are performed on exit — the user (or Loom) owns those tasks' lifecycle.

#### FR-7.4: Configuration source order

Env-var resolution order (later wins):

1. Defaults baked into the launcher (`LITHOS_AGENT_ID` per FR-7.1)
2. `~/.config/lithos-coding/launcher.toml` (optional, for `LITHOS_URL` and per-agent `claude_config_dir` / `codex_config_dir` defaults)
3. Process environment (`LITHOS_URL`, `LITHOS_TASK_ID`, `LITHOS_PRD_ID` already set in shell)
4. CLI arguments to `launch`

The launcher must validate `LITHOS_URL` reachability before launching the agent (call `lithos_stats` with a short timeout) and abort with a clear error if Lithos is unreachable, so the failure mode is fast and obvious rather than a flurry of MCP-tool errors mid-session.

#### FR-7.5: Pre-launch agent registration

Before launching the agent CLI, the launcher must call `lithos_agent_register` for the dispatched agent ID. This eliminates the cold-start race where the first MCP tool call would otherwise auto-register the agent (per the Lithos auto-registration model in §4.3 of the Lithos spec).

#### FR-7.6: Other `lithos-coding` subcommands

The same binary exposes additional subcommands for installation and diagnostics:

- `lithos-coding` (no subcommand) — runs as the stdio MCP server (current FR-1 behaviour). This is what Claude/Codex spawn.
- `lithos-coding serve` — explicit alias of the no-subcommand form.
- `lithos-coding install-skills --target ~/.claude-lithos/` — copies the shipped skill files (`CLAUDE-LITHOS.md`, `AGENTS-LITHOS.md`) and a starter `settings.json` into the target dir.
- `lithos-coding doctor` — checks `LITHOS_URL` reachability, agent CLIs on `$PATH`, presence of `~/.claude-lithos/`, and reports a green / amber / red summary.

#### FR-7.7: Out of launcher scope (deferred)

- Active-task state file (`~/.config/lithos-coding/active-task`) for "current task" pointer across shells — add only if Mode B's per-invocation argument proves friction in practice
- Multi-task-per-session support (one agent session attached to multiple tasks)
- Task creation with project / PRD / metadata — Mode C creates a minimal `interactive` task; richer creation is out of scope (use `lithos_task_create` directly or Loom)
- Wrapping agent CLIs beyond those listed in the FR-7.1 dispatch table (extension is a code change, not a runtime config)

---

## Non-Functional Requirements

- **NFR-1:** Standalone PyPI package — no dependency on lithos-loom or any orchestrator
- **NFR-2:** Minimal dependencies — FastMCP, httpx (or the Lithos MCP client); no heavy frameworks
- **NFR-3:** Graceful degradation — if `LITHOS_URL` is unreachable, tools must return informative errors rather than crashing the MCP server
- **NFR-4:** The package must work with both Claude (Anthropic) and Codex (OpenAI) MCP client implementations
- **NFR-5:** All Lithos writes must include `source_task` and `agent` fields — writes without task context are permitted but must log a warning

---

## Out of Scope

- Direct integration with Ralph++ (that is the orchestrator's responsibility)
- Project-level CLAUDE.md or AGENTS.md generation
- GitHub issue management
- Any UI or dashboard