"""Vault subcommands for ironspec."""

from __future__ import annotations

import sys
from pathlib import Path

import click


@click.group()
def vault():
    """Vault write and management commands."""
    pass


@vault.command("write")
@click.argument("project_root", type=click.Path(exists=True, file_okay=False))
@click.option("--vault-path", required=True, type=click.Path(), help="Path to Obsidian vault root.")
@click.option("--project", required=True, help="Project slug for subdirectory routing.")
@click.option(
    "--tool",
    type=click.Choice(["gsd", "speckit", "auto"]),
    default="auto",
    help="Source tool parser to use.",
)
def vault_write(project_root: str, vault_path: str, project: str, tool: str) -> None:
    """Parse PROJECT_ROOT and write IR nodes to the vault."""
    root = Path(project_root)
    vp = Path(vault_path)

    # Auto-detect or use specified tool
    if tool == "auto":
        from ironspec.parsers.gsd import detect_gsd
        from ironspec.parsers.speckit import detect_speckit

        gsd_result = detect_gsd(root)
        speckit_result = detect_speckit(root)
        gsd_conf = gsd_result.get("confidence", 0)
        speckit_conf = speckit_result.get("confidence", 0)

        # Map string confidence values to numbers for comparison
        def _conf_num(c: object) -> int:
            if c == "high":
                return 2
            if c == "low":
                return 1
            return 0

        gsd_n = _conf_num(gsd_conf)
        speckit_n = _conf_num(speckit_conf)

        if gsd_n == 0 and speckit_n == 0:
            click.echo(
                "ERROR: Could not auto-detect source tool. Use --tool to specify.",
                err=True,
            )
            sys.exit(1)
        elif gsd_n >= speckit_n:
            # Tie-break: GSD wins when confidence is equal
            tool = "gsd"
        else:
            tool = "speckit"

    if tool == "gsd":
        from ironspec.parsers.gsd import parse_gsd_project

        nodes = parse_gsd_project(root)
    else:
        from ironspec.parsers.speckit import parse_speckit_project

        nodes = parse_speckit_project(root)

    from ironspec.vault import write_to_vault

    result = write_to_vault(nodes, vp, project)

    for f in result.files_written:
        click.echo(f"WRITTEN: {f}")
    for f in result.files_skipped:
        click.echo(f"SKIPPED: {f}")
    for s in result.stubs_created:
        click.echo(f"STUB: {s}")
    if result.warnings:
        click.echo(f"\n{len(result.warnings)} warning(s) encountered.", err=True)
        sys.exit(2)
