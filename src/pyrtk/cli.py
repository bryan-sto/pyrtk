# src/pyrtk/cli.py
from __future__ import annotations

import importlib.metadata
import sys

import typer

from . import cmds
from .tracker import report

app = typer.Typer(
    help="pyrtk - local RTK-equivalent, Python edition",
    context_settings={"ignore_unknown_options": True, "allow_extra_args": True},
)

_CTX = {"ignore_unknown_options": True, "allow_extra_args": True}

# -- Existing commands ---------------------------------------------------------

@app.command(context_settings=_CTX)
def git(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy git - compact status, log, diff, push output."""
    cmds.git.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def pytest(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy pytest - failures only."""
    cmds.pytest_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def ls(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Compress directory listing into tree structure."""
    cmds.ls_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def docker(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy docker ps/logs with dedup and compact table."""
    cmds.docker_cmd.run(ctx.args, verbose)


# -- Extended commands ---------------------------------------------------------

@app.command(context_settings=_CTX)
def ruff(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy ruff - violations grouped by rule code via JSON output."""
    cmds.ruff_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def grep(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy grep/rg - group matches by file with counts."""
    cmds.grep_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def find(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy find - collapse results to directory summary."""
    cmds.find_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def pip(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy pip/uv pip list - compact package table."""
    cmds.pip_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def read(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Read a source file with language-aware compression.

    Levels: none | minimal (default) | aggressive
    Example: pyrtk read src/main.py aggressive
    """
    cmds.read_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def err(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Run any command - return stderr and error-pattern lines only.

    Example: pyrtk err cargo build
    """
    cmds.err_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def test(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Run any test command - failures only. Works with pytest, Jest, Go test, RSpec.

    Example: pyrtk test go test ./...
    """
    cmds.test_cmd.run(ctx.args, verbose)


@app.command(context_settings=_CTX)
def cargo(ctx: typer.Context, verbose: bool = typer.Option(False, "--rtk-verbose")) -> None:
    """Proxy cargo - compact test, clippy, build output.

    Example: pyrtk cargo test
    """
    cmds.cargo_cmd.run(ctx.args, verbose)


# -- Utility commands ----------------------------------------------------------

@app.command()
def gain() -> None:
    """Show token savings report from MemCore."""
    report()


@app.command()
def dedup(file: str = typer.Argument(None)) -> None:
    """Deduplicate consecutive lines from a file or stdin."""
    from .core.filter import dedup as run_dedup

    try:
        if file:
            with open(file, encoding="utf-8") as f:
                content = f.read()
        else:
            content = sys.stdin.read()
    except FileNotFoundError:
        typer.echo(f"Error: file not found: {file}", err=True)
        raise typer.Exit(1)
    print(run_dedup(content))


@app.command()
def structure(file: str = typer.Argument(None)) -> None:
    """Extract structural schema from a JSON file or stdin."""
    from .core.filter import structure_only

    try:
        if file:
            with open(file, encoding="utf-8") as f:
                content = f.read()
        else:
            content = sys.stdin.read()
    except FileNotFoundError:
        typer.echo(f"Error: file not found: {file}", err=True)
        raise typer.Exit(1)
    print(structure_only(content))


@app.command()
def version() -> None:
    """Show pyrtk version."""
    try:
        pkg_version = importlib.metadata.version("pyrtk")
    except importlib.metadata.PackageNotFoundError:
        pkg_version = "0.2.0"
    typer.echo(f"pyrtk {pkg_version}")


if __name__ == "__main__":
    app()
