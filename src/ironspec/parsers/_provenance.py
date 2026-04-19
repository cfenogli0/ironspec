"""Cross-tool provenance footer parsing."""

from __future__ import annotations

import re

# Matches the PROVENANCE_TEMPLATE format from ironspec.emitters.gsd:
# *IronSpec Provenance: source_tool={source_tool}, node={node_id}, schema={schema_version}*
_PROVENANCE_RE = re.compile(
    r"\*IronSpec Provenance: source_tool=(\S+), node=(\S+), schema=(\S+)\*"
)


def parse_provenance_footer(content: str) -> dict | None:
    """Parse an IronSpec provenance footer from the last 10 lines of content.

    Restricts search to the last 10 lines to prevent false positives from
    provenance text appearing in the body (Pitfall 7, RESEARCH.md).

    Args:
        content: Full file content to search.

    Returns:
        Dict with source_tool, node_id, schema_version if footer found.
        None if no valid footer present.
    """
    if not content:
        return None

    tail_lines = content.splitlines()[-10:]
    tail = "\n".join(tail_lines)

    match = _PROVENANCE_RE.search(tail)
    if not match:
        return None

    return {
        "source_tool": match.group(1).rstrip(","),
        "node_id": match.group(2).rstrip(","),
        "schema_version": match.group(3).rstrip(","),
    }
