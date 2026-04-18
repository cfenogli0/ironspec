"""CLI subcommands for ironspec."""

from __future__ import annotations

import sys
from pathlib import Path

import click


@click.command()
@click.argument("files", nargs=-1, required=True, type=click.Path(exists=False))
def validate(files: tuple[str, ...]) -> None:
    """Validate IR documents against the schema."""
    from ironspec.validate.schema import validate_document

    exit_code = 0
    for filepath in files:
        result = validate_document(Path(filepath))
        if not result.valid:
            for err in result.errors:
                click.echo(f"ERROR: {filepath}: {err}", err=True)
            exit_code = max(exit_code, 1)
        elif result.warnings:
            for w in result.warnings:
                click.echo(f"WARN: {filepath}: {w}", err=True)
            exit_code = max(exit_code, 2)
        else:
            click.echo(f"OK: {filepath}")

    sys.exit(exit_code)
