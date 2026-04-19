"""Vault writer - maps IR nodes to Obsidian vault paths with DAG wiring.

Handles:
- Path routing per D-09 (specs/{project}/, constitutions/, imports/raw/, reports/)
- Dual-representation wikilinks per D-10 (frontmatter arrays + [[wikilink]] body)
- Stub generation for missing dependency targets per D-11
- Content-hash idempotency per D-13
- Warning report aggregation per D-14
- Vault boundary enforcement per D-15 (symlink-safe)
"""

from __future__ import annotations

import hashlib
import io as _io
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.warnings import EmitWarning
from ironspec.vault.stub import generate_stub

_yaml = YAML()
_yaml.preserve_quotes = True


# ---------------------------------------------------------------------------
# Exception
# ---------------------------------------------------------------------------


class VaultAccessError(Exception):
    """Raised when a write would escape VAULT_PATH/specs/."""

    pass


# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------


@dataclass
class VaultWriteResult:
    """Result of a write_to_vault call."""

    files_written: list[str] = field(default_factory=list)
    files_skipped: list[str] = field(default_factory=list)
    stubs_created: list[str] = field(default_factory=list)
    warnings: list[EmitWarning] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Boundary enforcement (D-15)
# ---------------------------------------------------------------------------


def assert_vault_access(path: Path, vault_path: Path) -> None:
    """Raise VaultAccessError if path resolves outside vault_path/specs/.

    Resolves both paths (following symlinks) before comparison to prevent:
    - ../traversal attacks
    - Symlink escape attacks
    """
    allowed = vault_path.resolve() / "specs"
    resolved = path.resolve()
    try:
        resolved.relative_to(allowed)
    except ValueError:
        raise VaultAccessError(
            f"Write blocked: {resolved} is outside {allowed}"
        )


# ---------------------------------------------------------------------------
# Idempotency helpers (D-13)
# ---------------------------------------------------------------------------


def _content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def _write_if_changed(path: Path, content: str, vault_path: Path) -> bool:
    """Write content to path only if it differs from existing content.

    Returns True if file was written, False if skipped (identical content).
    Enforces vault boundary before any write.
    """
    assert_vault_access(path, vault_path)
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if _content_hash(existing) == _content_hash(content):
            return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _ext_data(node: Any) -> dict:
    """Extract extensions.data from a node, handling both dict and model forms."""
    ext = node.extensions
    if ext is None:
        return {}
    if isinstance(ext, dict):
        return ext.get("data", {})
    if hasattr(ext, "data"):
        return ext.data
    return {}


def _is_raw_import(node: Any) -> bool:
    """Return True if node is a raw import ContextNode."""
    if node.type != "context":
        return False
    return _ext_data(node).get("raw_import", False) is True


# ---------------------------------------------------------------------------
# Path routing (D-09)
# ---------------------------------------------------------------------------


def _route_node(node: Any, vault_path: Path, project: str) -> Path:
    """Route a node to its vault path based on type."""
    base = vault_path / "specs" / project
    if _is_raw_import(node):
        return base / "imports" / "raw" / f"{node.id}.md"
    if node.type == "constitution":
        return base / "constitutions" / f"{node.id}.md"
    return base / f"{node.id}.md"


# ---------------------------------------------------------------------------
# Frontmatter serialization
# ---------------------------------------------------------------------------


def _node_to_frontmatter(node: Any) -> dict[str, Any]:
    """Extract IR node fields to a frontmatter dict for vault note creation."""
    fm: dict[str, Any] = {
        "id": node.id,
        "title": node.title,
        "type": node.type,
        "status": node.status,
        "schema_version": node.schema_version,
        "source_tool": node.source_tool,
    }
    if node.goal:
        fm["goal"] = node.goal
    if node.depends_on:
        fm["depends_on"] = node.depends_on
    if node.derived_from:
        fm["derived_from"] = node.derived_from
    if node.supersedes:
        fm["supersedes"] = node.supersedes
    if node.governed_by:
        fm["governed_by"] = node.governed_by
    if hasattr(node, "origin_id") and node.origin_id:
        fm["origin_id"] = node.origin_id
    if node.related:
        fm["related"] = node.related
    if node.source_file:
        fm["source_file"] = node.source_file
    if node.imported_at:
        fm["imported_at"] = node.imported_at.isoformat()
    if node.children:
        fm["children"] = node.children
    if node.in_scope:
        fm["in_scope"] = node.in_scope
    if node.out_of_scope:
        fm["out_of_scope"] = node.out_of_scope
    if node.constraints:
        fm["constraints"] = node.constraints
    if hasattr(node, "acceptance_criteria") and node.acceptance_criteria:
        fm["acceptance_criteria"] = [
            {"description": ac.description, "verifiable": ac.verifiable}
            if hasattr(ac, "description")
            else ac
            for ac in node.acceptance_criteria
        ]
    if node.parse_warnings:
        fm["parse_warnings"] = node.parse_warnings
    if node.emit_warnings:
        fm["emit_warnings"] = node.emit_warnings
    if node.extensions:
        fm["extensions"] = node.extensions
    if node.emit_targets:
        fm["emit_targets"] = node.emit_targets
    if hasattr(node, "principles") and node.principles:
        fm["principles"] = node.principles
    return fm


# ---------------------------------------------------------------------------
# Wikilink body renderer (D-10)
# ---------------------------------------------------------------------------


def _render_body(node: Any) -> str:
    """Render a vault note body with wikilinks for all relationship edges."""
    lines: list[str] = [f"\n# {node.title}\n"]

    if node.goal:
        lines.append(f"\n## Goal\n\n{node.goal}\n")
    if node.context:
        lines.append(f"\n## Context\n\n{node.context}\n")

    if hasattr(node, "acceptance_criteria") and node.acceptance_criteria:
        lines.append("\n## Acceptance Criteria\n")
        for ac in node.acceptance_criteria:
            desc = ac.description if hasattr(ac, "description") else str(ac)
            lines.append(f"- [ ] {desc}")
        lines.append("")

    if hasattr(node, "principles") and node.principles:
        lines.append("\n## Principles\n")
        for i, p in enumerate(node.principles, 1):
            lines.append(f"{i}. {p}")
        lines.append("")

    if node.depends_on:
        lines.append("\n## Dependencies\n")
        for dep_id in node.depends_on:
            lines.append(f"- [[{dep_id}]]")
        lines.append("")

    rel_lines: list[str] = []
    if node.derived_from:
        rel_lines.append(f"**Derived from:** [[{node.derived_from}]]")
    if node.supersedes:
        rel_lines.append(f"**Supersedes:** [[{node.supersedes}]]")
    if hasattr(node, "origin_id") and node.origin_id:
        rel_lines.append(f"**Origin:** [[{node.origin_id}]]")
    if node.governed_by:
        rel_lines.append("\n**Governed by:**")
        for gov_id in node.governed_by:
            rel_lines.append(f"- [[{gov_id}]]")
    if node.related:
        rel_lines.append("\n**Related:**")
        for rel_id in node.related:
            rel_lines.append(f"- [[{rel_id}]]")

    if rel_lines:
        lines.append("\n## Relationships\n")
        lines.extend(rel_lines)
        lines.append("")

    if node.children:
        lines.append("\n## Children\n")
        for child_id in node.children:
            lines.append(f"- [[{child_id}]]")
        lines.append("")

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Warning report (D-14)
# ---------------------------------------------------------------------------


def _write_warning_report(
    all_warnings: list[EmitWarning],
    vault_path: Path,
    project: str,
) -> str | None:
    """Write an aggregated warning report to specs/{project}/reports/.

    Returns the report path string, or None if there were no warnings.
    """
    if not all_warnings:
        return None

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    report_id = f"warn-report-{timestamp}"
    report_path = vault_path / "specs" / project / "reports" / f"{report_id}.md"

    errors = [w for w in all_warnings if w.severity == "error"]
    warns = [w for w in all_warnings if w.severity == "warn"]
    infos = [w for w in all_warnings if w.severity == "info"]

    metadata: dict[str, Any] = {
        "id": report_id,
        "type": "warning-report",
        "generated_at": timestamp,
        "total_errors": len(errors),
        "total_warnings": len(warns),
        "total_info": len(infos),
    }

    body_lines = [f"\n# Warning Report: {timestamp}\n"]
    body_lines.append("\n## Summary\n")
    body_lines.append(
        f"| Severity | Count |\n|---|---|\n"
        f"| Error | {len(errors)} |\n"
        f"| Warn | {len(warns)} |\n"
        f"| Info | {len(infos)} |\n"
    )

    for label, items in [("Errors", errors), ("Warnings", warns), ("Info", infos)]:
        if items:
            body_lines.append(f"\n## {label}\n")
            for w in items:
                body_lines.append(f"- **{w.severity}** `{w.field}`: {w.message}")
            body_lines.append("")

    body = "\n".join(body_lines)
    assert_vault_access(report_path, vault_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    write_frontmatter(report_path, metadata, body)
    return str(report_path)


# ---------------------------------------------------------------------------
# Main entry point (D-12)
# ---------------------------------------------------------------------------


def write_to_vault(
    nodes: list,
    vault_path: Path,
    project: str,
) -> VaultWriteResult:
    """Write a list of IR nodes to the Obsidian vault.

    Pass 1: Write all nodes to their routed paths.
    Pass 2: Generate stubs for missing dependency targets.
    Pass 3: Write a warning report if any parse_warnings exist.

    Returns VaultWriteResult with files_written, files_skipped, stubs_created, warnings.
    """
    result = VaultWriteResult()
    nodes_by_id: dict[str, Any] = {}
    all_referenced_ids: set[str] = set()

    # Pass 1: Write all nodes
    for node in nodes:
        nodes_by_id[node.id] = node
        target_path = _route_node(node, vault_path, project)
        fm = _node_to_frontmatter(node)
        body = _render_body(node)

        stream = _io.StringIO()
        _yaml.dump(fm, stream)
        yaml_str = stream.getvalue()
        full_content = f"---\n{yaml_str}---\n{body}"

        written = _write_if_changed(target_path, full_content, vault_path)
        path_str = str(target_path)
        if written:
            result.files_written.append(path_str)
        else:
            result.files_skipped.append(path_str)

        # Collect all referenced IDs for stub generation
        for dep_id in node.depends_on:
            all_referenced_ids.add(dep_id)
        if node.derived_from:
            all_referenced_ids.add(node.derived_from)
        if node.supersedes:
            all_referenced_ids.add(node.supersedes)
        for gov_id in node.governed_by:
            all_referenced_ids.add(gov_id)
        for rel_id in node.related:
            all_referenced_ids.add(rel_id)

    # Pass 2: Generate stubs for missing targets (D-11)
    existing_ids = set(nodes_by_id.keys())
    missing_ids = all_referenced_ids - existing_ids
    for mid in sorted(missing_ids):
        stub_check_path = vault_path / "specs" / project / f"{mid}.md"
        if not stub_check_path.exists():
            stub_path = generate_stub(mid, vault_path, project)
            result.stubs_created.append(str(stub_path))

    # Pass 3: Aggregate parse_warnings as EmitWarnings and write report (D-14)
    vault_warnings: list[EmitWarning] = []
    for node in nodes:
        for pw in node.parse_warnings:
            vault_warnings.append(
                EmitWarning(
                    code=pw.get("code", "unknown") if isinstance(pw, dict) else pw.code,
                    field=pw.get("field", "") if isinstance(pw, dict) else pw.field,
                    severity=(
                        pw.get("severity", "info") if isinstance(pw, dict) else pw.severity
                    ),
                    message=pw.get("message", "") if isinstance(pw, dict) else pw.message,
                )
            )
    result.warnings = vault_warnings
    report_path = _write_warning_report(vault_warnings, vault_path, project)
    if report_path:
        result.files_written.append(report_path)

    return result
