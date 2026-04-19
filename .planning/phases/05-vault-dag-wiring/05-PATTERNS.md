# Phase 5: Vault DAG Wiring - Pattern Map

**Mapped:** 2026-04-18
**Files analyzed:** 9 new/modified files
**Analogs found:** 9 / 9

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `src/ironspec/vault/__init__.py` | module init | -- | `src/ironspec/cli/__init__.py` | role-match |
| `src/ironspec/vault/writer.py` | service | batch + file-I/O | `src/ironspec/emitters/gsd.py` | exact |
| `src/ironspec/vault/stub.py` | utility | file-I/O | `src/ironspec/parsers/_registry.py` (create_raw_import) | role-match |
| `src/ironspec/parsers/_provenance.py` | utility | transform | `src/ironspec/parsers/_constitution.py` | exact |
| `src/ironspec/parsers/_conventions.py` | utility | file-I/O + transform | `src/ironspec/parsers/_constitution.py` | exact |
| `src/ironspec/parsers/gsd.py` | parser | file-I/O (EXTENDED) | itself | self |
| `src/ironspec/cli/vault.py` | CLI command | request-response | `src/ironspec/cli/main.py` | exact |
| `src/ironspec/cli/__init__.py` | module init | -- | itself | self |
| `tests/test_vault_writer.py` | test | batch | `tests/test_speckit_emitter.py` | exact |
| `tests/test_vault_boundary.py` | test | file-I/O | `tests/test_io.py` | role-match |
| `tests/test_vault_queries.py` | test | file-I/O | `tests/test_cli.py` | role-match |
| `tests/fixtures/vault/` | test fixture | static | `tests/conftest.py` (project trees) | role-match |

---

## Pattern Assignments

### `src/ironspec/vault/__init__.py` (module init)

**Analog:** `src/ironspec/cli/__init__.py` (lines 1-15)

**Core pattern** (lines 1-15):
```python
"""IronSpec vault writer."""

from ironspec.vault.writer import VaultAccessError, VaultWriteResult, write_to_vault

__all__ = ["write_to_vault", "VaultWriteResult", "VaultAccessError"]
```

---

### `src/ironspec/vault/writer.py` (service, batch + file-I/O)

**Analog:** `src/ironspec/emitters/gsd.py`

**Imports pattern** (lines 1-22):
```python
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from pathlib import Path

from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.warnings import EmitWarning
```

**Result dataclass pattern** (lines 24-30 of gsd.py):
```python
@dataclass
class VaultWriteResult:
    """Result of a write_to_vault operation."""

    files_written: list[str] = field(default_factory=list)
    files_skipped: list[str] = field(default_factory=list)
    stubs_created: list[str] = field(default_factory=list)
    warnings: list[EmitWarning] = field(default_factory=list)
```

**Entry function signature pattern** (lines 96-112 of gsd.py):
```python
def write_to_vault(
    nodes: list,
    vault_path: Path,
    project: str,
) -> VaultWriteResult:
    """Write IR nodes to Obsidian vault.

    Args:
        nodes: List of AnyIRNode instances (parser output).
        vault_path: Path to the Obsidian vault root.
        project: Project slug for subdirectory routing (D-09).

    Returns VaultWriteResult with files_written, files_skipped,
    stubs_created, and any warnings.
    """
    result = VaultWriteResult()
    # ... node routing, body rendering, hash comparison, stub generation
    return result
```

**Node type dispatch pattern** (lines 132-156 of gsd.py):
```python
for n in nodes:
    nodes_by_id[n.id] = n
    if _is_raw_import(n):
        # route to imports/raw/
        continue
    if n.type == "spec":
        ...
    elif n.type == "constitution":
        ...
    elif n.type == "context":
        ...
```

**Warning accumulation pattern** (lines 167-181 of gsd.py):
```python
result.warnings.append(EmitWarning(
    code="vault.inexpressible_field",
    field="status",
    severity="info",
    message="...",
))
```

**_is_raw_import helper** (lines 74-79 of gsd.py -- copy verbatim):
```python
def _is_raw_import(node) -> bool:
    """Check if node is a raw-import ContextNode."""
    if node.type != "context":
        return False
    data = _ext_data(node)
    return data.get("raw_import", False) is True
```

**Boundary enforcement pattern** (new, referenced by D-15):
```python
class VaultAccessError(Exception):
    """Raised when a write would escape VAULT_PATH/specs/."""
    pass

def assert_vault_access(path: Path, vault_path: Path) -> None:
    """Raise VaultAccessError if path escapes vault_path/specs/."""
    allowed = vault_path.resolve() / "specs"
    resolved = path.resolve()
    try:
        resolved.relative_to(allowed)
    except ValueError:
        raise VaultAccessError(
            f"Write blocked: {resolved} is outside {allowed}"
        )
```

**Idempotency hash pattern** (mirrors `file_checksum` from `_registry.py` line 68-70):
```python
def _content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def _write_if_changed(path: Path, content: str, vault_path: Path) -> bool:
    """Write content to path only if content differs from existing file.

    Returns True if written, False if skipped.
    """
    assert_vault_access(path, vault_path)
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if _content_hash(existing) == _content_hash(content):
            return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True
```

**write_frontmatter call pattern** (lines 283-284 of gsd.py):
```python
write_frontmatter(ctx_path, {"title": ctx.title}, body_with_footer)
result.output_files.append(str(ctx_path))
```

**Wikilink rendering pattern** (from obsidian/templates/ir-spec-node.md lines 74-82):
```
## Dependencies

{{#each depends_on}}
- [[{{this}}]]
{{/each}}

## Relationships

**Derived from:** [[{{derived_from}}]]
{{#if supersedes}}**Supersedes:** [[{{supersedes}}]]{{/if}}
```
Python equivalent -- derive wikilink from node `id`, not from file path:
```python
def _render_relationships(node) -> str:
    lines = []
    if node.depends_on:
        lines.append("## Dependencies\n")
        for dep_id in node.depends_on:
            lines.append(f"- [[{dep_id}]]")
    if node.derived_from:
        lines.append(f"\n**Derived from:** [[{node.derived_from}]]")
    if node.supersedes:
        lines.append(f"**Supersedes:** [[{node.supersedes}]]")
    if node.governed_by:
        lines.append("\n**Governed by:**")
        for gov_id in node.governed_by:
            lines.append(f"- [[{gov_id}]]")
    return "\n".join(lines)
```

---

### `src/ironspec/vault/stub.py` (utility, file-I/O)

**Analog:** `src/ironspec/parsers/_registry.py` -- `create_raw_import()` (lines 73-109)

**Imports pattern**:
```python
from __future__ import annotations

from pathlib import Path

from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
```

**Core stub generation pattern** (modeled on create_raw_import structure):
```python
def generate_stub(node_id: str, vault_path: Path, project: str) -> Path:
    """Write a minimal stub note for a missing dependency target.

    Uses write_frontmatter() with a plain dict -- does NOT construct a Pydantic
    model, because status="stub" is not in StatusEnum (Pitfall 1 from RESEARCH.md).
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
```

---

### `src/ironspec/parsers/_provenance.py` (utility, transform)

**Analog:** `src/ironspec/parsers/_constitution.py`

**Imports pattern** (lines 1-11 of _constitution.py):
```python
"""Cross-tool provenance footer parsing."""

from __future__ import annotations

import re
from pathlib import Path
```

**Regex + extractor pattern** (lines 14-51 of _constitution.py):
```python
_PROVENANCE_RE = re.compile(
    r"\*IronSpec Provenance: source_tool=(\S+), node=(\S+), schema=(\S+)\*"
)

def parse_provenance_footer(content: str) -> dict | None:
    """Extract provenance metadata from emitted file content.

    Searches only the last 10 lines to avoid false positives in body text
    (Pitfall 7 from RESEARCH.md).

    Returns dict with source_tool, node_id, schema_version or None.
    """
    last_lines = "\n".join(content.splitlines()[-10:])
    match = _PROVENANCE_RE.search(last_lines)
    if not match:
        return None
    return {
        "source_tool": match.group(1).rstrip(","),
        "node_id": match.group(2).rstrip(","),
        "schema_version": match.group(3),
    }
```

**PROVENANCE_TEMPLATE to match against** (lines 34-37 of emitters/gsd.py):
```python
PROVENANCE_TEMPLATE = """
---
*IronSpec Provenance: source_tool={source_tool}, node={node_id}, schema={schema_version}*
"""
```

---

### `src/ironspec/parsers/_conventions.py` (utility, file-I/O + transform)

**Analog:** `src/ironspec/parsers/_constitution.py` (entire file -- exact role match)

**Imports pattern** (lines 1-12 of _constitution.py):
```python
"""GSD convention file parsing -- produces ConstitutionNode from convention sources."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.constitution import ConstitutionNode
```

**Principle extraction pattern** (lines 26-51 of _constitution.py -- reuse `_extract_principles` logic):
```python
# From _constitution.py lines 26-51:
# _BOLD_PRINCIPLE_RE matches "1. **Title**: body" format
# _PLAIN_PRINCIPLE_RE falls back to "1. Some text" format
# For GSD convention files: use ## heading + bullet-point content as principles
# Any ## heading block with bullets -> one principle per bullet
# Non-conforming content -> emit ParseWarning(code="gsd.convention_unstructured", ...)
```

**ConstitutionNode construction pattern** (lines 99-117 of _constitution.py):
```python
return ConstitutionNode(
    id=f"gsd-{project_slug}-constitution",
    title=title,
    schema_version=CURRENT_SCHEMA_VERSION,
    type="constitution",
    status="done",
    source_tool="gsd",
    source_file=str(path.relative_to(root)),
    imported_at=datetime.now(timezone.utc),
    derived_from=raw_import_id,
    principles=principles,
    constraints=constraints,
    extensions={
        "tool": "gsd",
        "data": {
            "principle_count": len(principles),
            "convention_source": "primary",  # or "fallback"
        },
    },
)
```

**Convention file discovery pattern** (D-07 priority chain):
```python
CODEBASE_DIR = Path(".planning/codebase")
PRIMARY_FILES = ["CONVENTIONS.md", "ARCHITECTURE.md", "STACK.md"]
FALLBACK_FILES = ["CLAUDE.md", "AGENTS.md", Path(".claude/CLAUDE.md")]

def discover_convention_files(root: Path) -> list[Path]:
    """Return convention file paths per D-07 priority chain.

    Primary: .planning/codebase/ files if they exist.
    Fallback: CLAUDE.md / AGENTS.md only if primary absent.
    """
    codebase_dir = root / ".planning" / "codebase"
    primary = [codebase_dir / f for f in PRIMARY_FILES if (codebase_dir / f).is_file()]
    if primary:
        return primary
    fallback = []
    for name in ["CLAUDE.md", "AGENTS.md"]:
        p = root / name
        if p.is_file():
            fallback.append(p)
    claude_nested = root / ".claude" / "CLAUDE.md"
    if claude_nested.is_file():
        fallback.append(claude_nested)
    return fallback
```

---

### `src/ironspec/parsers/gsd.py` (EXTENDED)

**Analog:** itself -- add convention discovery call at the end of `parse_gsd_project()`

**Integration point** (after line 416 `spec_node.children = spec_children`, before `registry.save()`):
```python
# D-06/D-07/D-08: parse convention files if present
from ironspec.parsers._conventions import discover_convention_files, parse_convention_files

convention_files = discover_convention_files(root)
if convention_files:
    constitution_node, conv_warnings = parse_convention_files(
        convention_files, project_slug, root, registry
    )
    if constitution_node:
        nodes.append(constitution_node)
        # Wire governed_by onto SpecNode (Pitfall 6: must wire edges)
        spec_node.governed_by = [constitution_node.id]
    all_warnings.extend(conv_warnings)
```

**Existing ParseWarning emit pattern** (lines 363-373 of gsd.py -- same structure for convention warnings):
```python
phase_warnings.append(
    ParseWarning(
        code="gsd.convention_unstructured",
        field="content",
        severity="info",
        message=(
            f"Convention content in {f.name} could not be mapped to structured principles. "
            "Attached as raw content."
        ),
        source_excerpt=None,
    )
)
```

---

### `src/ironspec/cli/vault.py` (CLI command, request-response)

**Analog:** `src/ironspec/cli/main.py`

**Imports pattern** (lines 1-9 of main.py):
```python
"""Vault subcommands for ironspec."""

from __future__ import annotations

import sys
from pathlib import Path

import click
```

**Click command pattern** (lines 11-31 of main.py):
```python
@click.group()
def vault():
    """Vault write and management commands."""
    pass


@vault.command("write")
@click.argument("project_root", type=click.Path(exists=True, file_okay=False))
@click.option("--vault-path", required=True, type=click.Path(), help="Path to Obsidian vault root.")
@click.option("--project", required=True, help="Project slug for subdirectory routing.")
def vault_write(project_root: str, vault_path: str, project: str) -> None:
    """Parse PROJECT_ROOT and write IR nodes to the vault."""
    from ironspec.parsers.gsd import parse_gsd_project
    from ironspec.vault import write_to_vault

    nodes = parse_gsd_project(Path(project_root))
    result = write_to_vault(nodes, Path(vault_path), project)

    for f in result.files_written:
        click.echo(f"WRITTEN: {f}")
    for f in result.files_skipped:
        click.echo(f"SKIPPED: {f}")
    for s in result.stubs_created:
        click.echo(f"STUB: {s}")
    if result.warnings:
        for w in result.warnings:
            click.echo(f"WARN: {w.field}: {w.message}", err=True)
        sys.exit(2)
```

---

### `src/ironspec/cli/__init__.py` (EXTENDED)

**Analog:** itself (lines 1-15)

**Extension pattern** -- add vault group after existing validate command:
```python
from ironspec.cli.vault import vault  # noqa: E402

cli.add_command(vault)
```

---

### `tests/test_vault_writer.py` (test, batch)

**Analog:** `tests/test_speckit_emitter.py` and `tests/test_cli.py`

**File header pattern** (lines 1-12 of test_gsd_parser.py):
```python
"""Tests for the vault writer: path routing, wikilinks, stubs, idempotency, warning reports."""

from __future__ import annotations

from pathlib import Path

import pytest
```

**Test class structure pattern** (lines 14-60 of test_gsd_parser.py):
```python
class TestNodeRouting:
    """Tests for route_node() path mapping per D-09."""

    def test_spec_node_routes_to_project_root(self, tmp_path: Path):
        ...

    def test_constitution_routes_to_constitutions_subdir(self, tmp_path: Path):
        ...

    def test_raw_import_routes_to_imports_raw(self, tmp_path: Path):
        ...


class TestWikilinks:
    """Tests for dual-representation wikilinks (VALT-04, D-10)."""

    def test_depends_on_rendered_in_frontmatter_and_body(self, tmp_path: Path):
        ...


class TestStubGeneration:
    """Tests for stub generation (VALT-05, D-11)."""

    def test_stub_created_for_missing_dependency(self, tmp_path: Path):
        ...


class TestIdempotency:
    """Tests for hash-based idempotency (D-13)."""

    def test_identical_content_skipped(self, tmp_path: Path):
        ...

    def test_changed_content_overwritten(self, tmp_path: Path):
        ...


class TestWarningReport:
    """Tests for warning report filing (VALT-08, D-14)."""

    def test_warning_report_filed_when_warnings_exist(self, tmp_path: Path):
        ...
```

**Helper pattern using write_frontmatter** (lines 21-50 of test_cli.py):
```python
def _make_spec_node(tmp_path: Path) -> object:
    """Build a minimal SpecNode for vault writer tests."""
    from ironspec.models import SpecNode
    from ironspec.models.warnings import AcceptanceCriterion

    return SpecNode(
        id="test-spec-001",
        title="Test Spec",
        schema_version="0.1.0",
        type="spec",
        status="draft",
        goal="Test goal",
        source_tool="native",
        acceptance_criteria=[AcceptanceCriterion(description="works", verifiable=True)],
    )
```

---

### `tests/test_vault_boundary.py` (test, file-I/O)

**Analog:** `tests/test_io.py`

**Structure pattern**:
```python
"""Tests for VaultAccessError boundary enforcement (VALT-06, D-15)."""

from __future__ import annotations

from pathlib import Path

import pytest

from ironspec.vault.writer import VaultAccessError, assert_vault_access


class TestVaultBoundaryEnforcement:
    def test_valid_path_passes(self, tmp_path: Path):
        vault = tmp_path / "vault"
        target = vault / "specs" / "project" / "node-001.md"
        assert_vault_access(target, vault)  # must not raise

    def test_traversal_raises(self, tmp_path: Path):
        vault = tmp_path / "vault"
        target = tmp_path / "outside" / "evil.md"
        with pytest.raises(VaultAccessError):
            assert_vault_access(target, vault)

    def test_symlink_escape_raises(self, tmp_path: Path):
        vault = tmp_path / "vault"
        vault.mkdir(parents=True)
        outside = tmp_path / "outside"
        outside.mkdir()
        link = vault / "specs" / "link"
        link.parent.mkdir(parents=True)
        link.symlink_to(outside)
        target = link / "evil.md"
        with pytest.raises(VaultAccessError):
            assert_vault_access(target, vault)
```

---

### `tests/test_vault_queries.py` (test, file-I/O)

**Analog:** `tests/test_io.py` + `tests/test_cli.py` fixture pattern

**Static fixture vault pattern** (D-16):
```python
"""Dataview query frontmatter assertion tests (VALT-07, D-16)."""

from __future__ import annotations

from pathlib import Path

import pytest

from ironspec.io.frontmatter import read_frontmatter

FIXTURE_VAULT = Path(__file__).parent / "fixtures" / "vault"


class TestDataviewContracts:
    """Verify frontmatter fields and wikilinks that Dataview queries depend on."""

    def test_spec_node_has_depends_on_array(self):
        node_path = FIXTURE_VAULT / "specs" / "ironspec" / "test-spec-001.md"
        fm, _ = read_frontmatter(node_path)
        assert isinstance(fm.get("depends_on"), list)

    def test_depends_on_wikilinks_in_body(self):
        node_path = FIXTURE_VAULT / "specs" / "ironspec" / "test-spec-001.md"
        fm, body = read_frontmatter(node_path)
        for dep_id in fm.get("depends_on", []):
            assert f"[[{dep_id}]]" in body

    def test_raw_import_in_correct_path(self):
        raw_dir = FIXTURE_VAULT / "specs" / "ironspec" / "imports" / "raw"
        assert raw_dir.is_dir()
        assert len(list(raw_dir.glob("*.md"))) >= 1

    def test_constitution_in_constitutions_dir(self):
        const_dir = FIXTURE_VAULT / "specs" / "ironspec" / "constitutions"
        assert const_dir.is_dir()
        assert len(list(const_dir.glob("*.md"))) >= 1

    def test_stub_has_status_stub(self):
        stub_files = list((FIXTURE_VAULT / "specs" / "ironspec").glob("*.md"))
        stubs = [f for f in stub_files if f.stem.startswith("stub-")]
        for s in stubs:
            fm, _ = read_frontmatter(s)
            assert fm.get("status") == "stub"
```

---

### `tests/fixtures/vault/` (static fixture directory)

**Analog:** `tests/conftest.py` project tree fixtures -- but static files on disk rather than `tmp_path`

**Directory structure pattern** (D-17):
```
tests/fixtures/vault/
  specs/
    ironspec/
      test-spec-001.md        # real SpecNode with depends_on + wikilinks
      stub-missing-dep.md     # stub node (status=stub)
      imports/
        raw/
          raw-gsd-ironspec-ROADMAP-2026-01-01.md
      constitutions/
        gsd-ironspec-constitution.md
      reports/
        warn-report-20260418T000000.md
```

**File content pattern** -- use `write_frontmatter()` output format (from io/frontmatter.py):
```
---
id: test-spec-001
title: Test Spec
type: spec
status: draft
depends_on:
- stub-missing-dep
governed_by:
- gsd-ironspec-constitution
---

# Test Spec

## Dependencies

- [[stub-missing-dep]]

## Relationships

**Governed by:**
- [[gsd-ironspec-constitution]]
```

---

## Shared Patterns

### EmitResult / result dataclass pattern
**Source:** `src/ironspec/emitters/gsd.py` lines 24-30
**Apply to:** `src/ironspec/vault/writer.py` (VaultWriteResult mirrors EmitResult)
```python
@dataclass
class EmitResult:
    output_files: list[str] = field(default_factory=list)
    warnings: list[EmitWarning] = field(default_factory=list)
    success: bool = True
```

### write_frontmatter call site
**Source:** `src/ironspec/io/frontmatter.py` lines 54-68
**Apply to:** `vault/writer.py`, `vault/stub.py`, all files that create vault notes
```python
def write_frontmatter(path: Path, metadata: dict[str, Any], body: str) -> None:
    """Write a file with YAML frontmatter + body."""
    # Always call: path.parent.mkdir(parents=True, exist_ok=True) first
    # or rely on write_frontmatter doing it internally (it does, line 63)
```

### ParseWarning / EmitWarning construction
**Source:** `src/ironspec/models/warnings.py` lines 17-38
**Apply to:** `_provenance.py`, `_conventions.py`, `vault/writer.py`
```python
EmitWarning(
    code="vault.some_code",
    field="field_name",
    severity="info",   # or "warn" or "error"
    message="Human-readable message.",
)
```

### read_frontmatter for idempotency check and test assertions
**Source:** `src/ironspec/io/frontmatter.py` lines 18-42
**Apply to:** `vault/writer.py` (hash comparison), `tests/test_vault_queries.py` (assertions)
```python
fm, body = read_frontmatter(path)
# fm is a plain dict; body is the markdown body string
```

### file_checksum / SHA-256 content hash
**Source:** `src/ironspec/parsers/_registry.py` lines 68-70
**Apply to:** `vault/writer.py` (_content_hash function)
```python
def file_checksum(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
# For content string: hashlib.sha256(content.encode("utf-8")).hexdigest()
```

### from __future__ import annotations + stdlib typing
**Source:** All existing src files (universal)
**Apply to:** All new `.py` files in this phase
```python
from __future__ import annotations
# Use Optional[str] from typing for Python 3.10 compat in type hints
```

### Test class grouping by behavior
**Source:** `tests/test_gsd_parser.py` lines 14-60, `tests/test_cli.py` lines 98-182
**Apply to:** `tests/test_vault_writer.py`, `tests/test_vault_boundary.py`, `tests/test_vault_queries.py`
Pattern: `class Test{BehaviorGroup}` with docstring naming the requirement ID, one method per behavior.

---

## No Analog Found

All Phase 5 files have strong analogs in the existing codebase. No files require falling back to RESEARCH.md patterns alone.

| File | Note |
|---|---|
| `tests/fixtures/vault/` | No existing static fixture vault; closest analog is conftest.py `tmp_path` fixtures. Create as real files on disk. |

---

## Critical Notes for Planner

**origin_id field missing from IRNode:** D-01 requires `origin_id` on cross-tool provenance nodes. `IRNode.base.py` has no `origin_id` field. Add `origin_id: Optional[str] = None` to `IRNode` in `base.py` as a backward-compatible change before implementing `_provenance.py`. This is a model modification required by vault writer logic.

**StatusEnum does not include "stub":** Write stubs using `write_frontmatter()` with a plain dict (not a Pydantic model). Do not add `stub` to `StatusEnum`.

**Wikilinks use node id, not filename:** Always `[[{node.id}]]` never `[[{path.name}]]`.

**assert_vault_access on both sides:** Call `.resolve()` on both `vault_path` AND the write target path, not just one.

**Footer regex restricted to last 10 lines:** Prevents false positives from documentation body text (Pitfall 7).

---

## Metadata

**Analog search scope:** `src/ironspec/`, `tests/`, `obsidian/templates/`
**Files scanned:** 14
**Pattern extraction date:** 2026-04-18
