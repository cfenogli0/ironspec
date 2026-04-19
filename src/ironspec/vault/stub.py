"""Stub generation for missing dependency targets."""

from __future__ import annotations

from pathlib import Path

from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION


def generate_stub(node_id: str, vault_path: Path, project: str) -> Path:
    """Create a stub vault note for a missing dependency target.

    The stub has status=stub and a minimal frontmatter to satisfy Dataview queries.
    Body notes the node is referenced but not yet imported.
    """
    stub_path = vault_path / "specs" / project / f"{node_id}.md"
    metadata = {
        "id": node_id,
        "title": f"[Stub] {node_id}",
        "type": "spec",
        "status": "stub",
        "schema_version": CURRENT_SCHEMA_VERSION,
    }
    body = (
        f"\n# [Stub] {node_id}\n\n"
        "This node is referenced as a dependency but has not been imported yet.\n"
    )
    stub_path.parent.mkdir(parents=True, exist_ok=True)
    write_frontmatter(stub_path, metadata, body)
    return stub_path
