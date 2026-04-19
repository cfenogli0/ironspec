"""IronSpec CLI."""

import click


@click.group()
def cli():
    """IronSpec - canonical IR for spec-driven development."""
    pass


# Register subcommands
from ironspec.cli.main import validate  # noqa: E402

cli.add_command(validate)

from ironspec.cli.vault import vault  # noqa: E402

cli.add_command(vault)

from ironspec.cli.translate import translate  # noqa: E402

cli.add_command(translate)
