"""Raw import registry for tracking file checksums and node IDs."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.context import ContextNode
from ironspec.models.warnings import Extensions


class Registry:
    """Tracks source file checksums and raw import node IDs.

    Stored as JSON mapping: {rel_path: {node_id, checksum}}.
    """

    def __init__(self, data: dict | None = None):
        self._data: dict[str, dict] = data or {}

    @classmethod
    def load(cls, path: Path) -> "Registry":
        """Load registry from JSON file. Returns empty if file doesn't exist."""
        if path.exists():
            with open(path, encoding="utf-8") as f:
                return cls(json.load(f))
        return cls()

    def save(self, path: Path) -> None:
        """Save registry to JSON file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2)

    def get(self, rel_path: str) -> dict | None:
        """Get registry entry for a file path."""
        return self._data.get(rel_path)

    def has_changed(self, rel_path: str, current_checksum: str) -> bool:
        """Check if file has changed since last parse."""
        entry = self._data.get(rel_path)
        if entry is None:
            return True
        return entry.get("checksum") != current_checksum

    def update(self, rel_path: str, node_id: str, checksum: str) -> None:
        """Update registry entry for a file."""
        self._data[rel_path] = {"node_id": node_id, "checksum": checksum}

    def prune(self, existing_paths: set[str]) -> list[str]:
        """Remove entries for files that no longer exist.

        Args:
            existing_paths: Set of relative paths that currently exist.

        Returns:
            List of pruned relative paths.
        """
        stale = [p for p in self._data if p not in existing_paths]
        for p in stale:
            del self._data[p]
        return stale


def file_checksum(path: Path) -> str:
    """Compute SHA-256 checksum of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def create_raw_import(
    source_path: Path,
    project_slug: str,
    rel_path: str,
) -> ContextNode:
    """Create a raw import ContextNode for a source file.

    Raw imports use source_tool=native to avoid the derived_from validator
    (they are roots of the derivation chain).
    """
    raw_bytes = source_path.read_bytes()
    content = raw_bytes.decode("utf-8")
    # Use raw bytes for checksum to match file_checksum() behavior.
    # read_text() strips BOM, causing divergence with read_bytes().
    checksum = hashlib.sha256(raw_bytes).hexdigest()
    timestamp = datetime.now(timezone.utc).isoformat()

    return ContextNode(
        id=f"raw-gsd-{project_slug}-{source_path.stem}-{timestamp[:10]}",
        title=f"Raw Import: {source_path.name}",
        version=timestamp[:10],
        schema_version=CURRENT_SCHEMA_VERSION,
        type="context",
        status="done",
        source_tool="native",
        source_file=rel_path,
        imported_at=datetime.now(timezone.utc),
        content=content,
        extensions={
            "tool": "gsd",
            "data": {
                "raw_import": True,
                "checksum": checksum,
                "original_path": rel_path,
            },
        },
    )
