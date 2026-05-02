"""Top-level CLI dispatcher for the ``lithos-coding`` binary.

The package exposes one console entry point — ``lithos-coding`` — with
subcommands per FR-7 of ``docs/requirements.md``:

* ``lithos-coding`` (no subcommand) — run as the stdio MCP server.
* ``lithos-coding serve`` — explicit alias of the no-subcommand form.
* ``lithos-coding launch claude [...]`` — launch Claude with Lithos context.
* ``lithos-coding launch codex [...]`` — launch Codex with Lithos context.
* ``lithos-coding install-skills --target ~/.claude-lithos/`` — copy skill files.
* ``lithos-coding doctor`` — check ``LITHOS_URL`` reachability and prerequisites.

This module is the dispatcher only — the heavy lifting lives in
:mod:`lithos_coding.server` (FR-1) and :mod:`lithos_coding.launcher` (FR-7).
"""

from __future__ import annotations

import typer

app = typer.Typer(
    name="lithos-coding",
    help="MCP server, launcher, and skill files for Lithos-aware coding agents.",
    no_args_is_help=False,
    add_completion=True,
)


@app.callback(invoke_without_command=True)
def _root(ctx: typer.Context) -> None:
    """Default to ``serve`` when invoked with no subcommand.

    Coding-agent MCP client configs typically register the server as
    ``{"command": "uvx", "args": ["lithos-coding"]}``. Defaulting to
    ``serve`` here means that registration works without forcing every
    settings.json to spell out ``["lithos-coding", "serve"]``.
    """
    if ctx.invoked_subcommand is None:
        _serve_impl()


@app.command()
def serve() -> None:
    """Run as the stdio MCP server. Equivalent to ``lithos-coding`` (no args)."""
    _serve_impl()


def _serve_impl() -> None:
    """Run the FastMCP server. Implementation lives in :mod:`lithos_coding.server`."""
    raise NotImplementedError("server.run() — implement per docs/requirements.md FR-1")


launch_app = typer.Typer(
    name="launch",
    help="Launch a coding agent (claude, codex) with Lithos context.",
    no_args_is_help=True,
)
app.add_typer(launch_app)


@launch_app.command("claude")
def launch_claude(
    task: str | None = typer.Argument(
        None,
        help="Task UUID or fuzzy title fragment. Omit for exploratory mode (Mode A).",
    ),
    new: str | None = typer.Option(
        None,
        "--new",
        help="Create a new interactive task with this title before launch (Mode C).",
    ),
    list_tasks: bool = typer.Option(
        False, "--list", help="List recent open tasks tagged 'interactive' and exit."
    ),
    resume: bool = typer.Option(
        False, "--resume", help="Resume the most recent open task tagged 'interactive'."
    ),
    task_id: str | None = typer.Option(
        None,
        "--task-id",
        help="Explicit-ID variant for scripts that already have a UUID.",
    ),
    no_prompt: bool = typer.Option(
        False,
        "--no-prompt",
        help="Skip the end-of-session task-completion prompt (for Mode C).",
    ),
) -> None:
    """Launch Claude in Lithos-aware mode (FR-7)."""
    raise NotImplementedError("launcher.launch('claude', ...) — implement per FR-7")


@launch_app.command("codex")
def launch_codex(
    task: str | None = typer.Argument(
        None,
        help="Task UUID or fuzzy title fragment. Omit for exploratory mode (Mode A).",
    ),
    new: str | None = typer.Option(
        None,
        "--new",
        help="Create a new interactive task with this title before launch (Mode C).",
    ),
    list_tasks: bool = typer.Option(
        False, "--list", help="List recent open tasks tagged 'interactive' and exit."
    ),
    resume: bool = typer.Option(
        False, "--resume", help="Resume the most recent open task tagged 'interactive'."
    ),
    task_id: str | None = typer.Option(
        None,
        "--task-id",
        help="Explicit-ID variant for scripts that already have a UUID.",
    ),
    no_prompt: bool = typer.Option(
        False,
        "--no-prompt",
        help="Skip the end-of-session task-completion prompt (for Mode C).",
    ),
) -> None:
    """Launch Codex in Lithos-aware mode (FR-7)."""
    raise NotImplementedError("launcher.launch('codex', ...) — implement per FR-7")


@app.command("install-skills")
def install_skills(
    target: str = typer.Option(
        ...,
        "--target",
        help="Destination dir, e.g. ~/.claude-lithos/ or ~/.codex-lithos/.",
    ),
) -> None:
    """Copy bundled skill files and a starter settings file into the target dir.

    See FR-7.6 / FR-4 / FR-5.
    """
    raise NotImplementedError(
        "skills.install(target) — implement per FR-4 / FR-5 / FR-7.6"
    )


@app.command()
def doctor() -> None:
    """Check ``LITHOS_URL`` reachability, agent CLI presence, skills installed.

    See FR-7.6.
    """
    raise NotImplementedError("doctor.run() — implement per FR-7.6")


if __name__ == "__main__":
    app()
