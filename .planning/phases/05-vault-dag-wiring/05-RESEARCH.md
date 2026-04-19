# Phase 5: Vault DAG Wiring - Research

**Researched:** 2026-04-18
**Domain:** Obsidian vault integration, Python path safety, DAG relationship wiring, Dataview query validation
**Confidence:** HIGH

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

**Cross-tool provenance model**
- D-01: Supersedes chain with origin_id. When a spec goes `GSD -> IR -> SpecKit -> (edit) -> re-parse`, the re-parsed IR node gets a `supersedes` link to the previous IR node AND an `origin_id` field pointing at the original source node. Vault renders this as a wikilink chain.
- D-02: Auto-deprecate original. When a cross-tool re-import supersedes a node, set `status=deprecated` on the original IR node. Consistent with same-tool supersedes behavior (PARS-09).
- D-03: Footer-based discovery. Parser reads the provenance footer (already written by emitters with source_tool, IR node ID, schema_version) during re-import and uses it to populate supersedes/origin_id automatically. No new files or flags needed.

**Constitution / conventions bidirectional mapping**
- D-04: Constitution and conventions are the same concept across tools. Both map to ConstitutionNode. SpecKit constitution.md and GSD convention files produce the same IR node type. Parse warnings note lossy mapping where GSD conventions are less structured.
- D-05: Full emit support in Phase 5. When emitting a ConstitutionNode to a GSD project, produce convention-like files. When emitting to SpecKit, produce constitution.md. The vault layer handles the bidirectional mapping.
- D-06: GSD parser extension for convention files is Phase 5 scope (not a separate phase). Natural part of vault DAG wiring since the vault needs these nodes for the full DAG.

**GSD convention file discovery**
- D-07: Priority chain for convention sources:
  1. Primary: `.planning/codebase/` files (CONVENTIONS.md, ARCHITECTURE.md, STACK.md from map-codebase). If these exist, use them.
  2. Fallback (only if primary doesn't exist): CLAUDE.md (project root), AGENTS.md (project root), .claude/CLAUDE.md, README.md conventions section (only if a `## Conventions` or similar heading exists).
- D-08: Convention files are detected but NOT parsed by default. Parser checks for their existence and only parses them when the primary `.planning/codebase/` files are absent.

**Vault path structure**
- D-09: Per-project subdirectories under `$VAULT_PATH/specs/`. Structure: `specs/{project}/` for IR nodes, `specs/{project}/imports/raw/` for raw imports, `specs/{project}/constitutions/` for constitution nodes, `specs/{project}/reports/` for warning reports.
- D-10: Frontmatter arrays + inline wikilinks for all relationship edges. Edges stored in frontmatter (e.g., `depends_on: ["feat-auth-001"]`) AND rendered as `[[wikilinks]]` in body sections. Dataview reads frontmatter; humans and graph view use inline links. Matches existing templates.
- D-11: Minimal stubs for missing dependency targets. Stub has `id`, `title="[Stub] {id}"`, `status=stub`, `type=spec`. Body says "This node is referenced as a dependency but has not been imported yet." Enough for Dataview queries to include it.

**Vault writer API**
- D-12: `write_to_vault(nodes: list[AnyIRNode], vault_path: Path, project: str) -> VaultWriteResult`. Returns files_written, files_skipped, stubs_created, warnings. Handles path resolution, wikilinks, stub generation, and warning reports internally.
- D-13: Overwrite-if-changed idempotency. Compare content hash of existing vault file vs what would be written. Skip if identical, overwrite if different. Log which files were updated. Safe for re-runs.

**Warning report nodes (VALT-08)**
- D-14: One warning report per `write_to_vault` call. Each vault write operation that encounters any warnings creates a single warning report node aggregating all warnings across all nodes in that batch. Filed to `specs/{project}/reports/`.

**Vault boundary enforcement**
- D-15: Strict path prefix + symlink resolution. Resolve all paths to absolute, resolve symlinks via `Path.resolve()`, then check that the resolved path starts with `$VAULT_PATH/specs/`. Raise `VaultAccessError` on violation. Prevents symlink escapes and `../` traversal.

**Test vault and Dataview validation**
- D-16: Static fixture vault + assertion scripts. Build a test vault directory with known nodes. Write Python tests that parse vault files and verify expected frontmatter fields and wikilinks are correct for each Dataview query's expectations.
- D-17: Real imports from this project + synthetic edges. Use ironspec's own `.planning/` and Phase 4 SpecKit fixtures as real imports. Add synthetic nodes with specific edge patterns to exercise all 25+ queries.

### Claude's Discretion
- Internal package layout for vault writer (e.g., `src/ironspec/vault/`)
- Exact VaultWriteResult fields beyond the core ones listed
- How to handle vault files that exist but weren't written by ironspec
- Dataview query adjustment for per-project subdirectory structure (existing queries use `FROM "specs/"`)
- Whether to update existing Obsidian templates in `obsidian/templates/` or generate them programmatically

### Deferred Ideas (OUT OF SCOPE)
- W3C PROV-DM compliant provenance model -- v2 (PROV-01)
- Vault provenance visualization (graph view integration) -- v2 (PROV-02)
- Vault integrity check command (`ironspec vault check`) -- v2 (TOOL-02)
- Live Obsidian/Dataview testing in CI -- deferred in favor of static fixture validation
</user_constraints>

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| VALT-01 | Raw import nodes filed to `$VAULT_PATH/specs/imports/raw/` | D-09 defines per-project path; vault writer maps ContextNode with raw_import=True to imports/raw/ subdir |
| VALT-02 | IR spec nodes filed to `$VAULT_PATH/specs/` | D-09 defines `specs/{project}/` root; vault writer maps SpecNode, PhaseNode, PlanNode, TaskNode here |
| VALT-03 | Constitution nodes filed to `$VAULT_PATH/specs/constitutions/` | D-09 defines constitutions subdir; vault writer maps ConstitutionNode here |
| VALT-04 | Wikilinks created for all relationship edges | D-10 defines dual-representation: frontmatter arrays + `[[wikilink]]` inline in body |
| VALT-05 | Stubs generated for missing dependency targets | D-11 defines minimal stub schema; vault writer collects all referenced IDs, checks which lack vault files, generates stubs |
| VALT-06 | Vault boundary enforcement via `assert_vault_access` | D-15 defines Path.resolve() + prefix check + VaultAccessError; all write paths go through this guard |
| VALT-07 | 25+ Dataview queries return correct results against a populated test vault | D-16/D-17 define static fixture vault + Python assertion tests validating frontmatter fields |
| VALT-08 | Warning report node filed to vault when warnings exist | D-14 defines one report per write_to_vault call, aggregating all batch warnings |
</phase_requirements>

---

## Summary

Phase 5 wires the existing parser output (list[AnyIRNode]) into an Obsidian vault as a queryable DAG. All the hard structural work is done: 7 node types, all relationship fields, frontmatter I/O, provenance footers, and the registry. Phase 5 is purely a vault integration layer that maps those nodes to the correct vault paths, renders relationship edges as wikilinks, enforces boundary safety, and validates the result against 25+ pre-written Dataview queries.

The three non-trivial implementation challenges are: (1) cross-tool provenance via footer parsing (D-01/D-02/D-03) -- requires a new footer-reader module that both parsers call during re-import to detect supersedes relationships; (2) the GSD convention file extension (D-06/D-07/D-08) -- adds a new parser code path to `parse_gsd_project()` for `.planning/codebase/` and fallback convention files that produce ConstitutionNodes; and (3) Dataview query validation without live Obsidian -- requires a test strategy that verifies frontmatter field presence and structure since Dataview itself cannot run in pytest.

The vault writer is a new top-level module (`src/ironspec/vault/`) with a single public entry point. It is stateless with respect to the IR models: it reads nodes, maps them to paths, renders body content using the existing template structures, and writes files. Idempotency is achieved by comparing SHA-256 of the would-be file content against what's on disk before any write.

**Primary recommendation:** Build the vault writer as `src/ironspec/vault/writer.py` with a `write_to_vault()` function and a `VaultWriteResult` dataclass. Add `assert_vault_access()` as a module-level guard called before every `Path.write_text()` in the writer. Add the footer-reader as `src/ironspec/parsers/_provenance.py` called by both GSD and SpecKit parsers. Add the GSD convention parser as `src/ironspec/parsers/_conventions.py` integrated into `parse_gsd_project()`.

---

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Vault path resolution | `src/ironspec/vault/writer.py` | -- | Central place for all path logic; no scattered path math |
| Vault boundary enforcement | `src/ironspec/vault/writer.py` | also used by Phase 6 skill | Single `assert_vault_access()` call before every write |
| Wikilink rendering | `src/ironspec/vault/writer.py` | -- | Body template functions live in writer since they are vault-format concerns |
| Stub generation | `src/ironspec/vault/writer.py` | -- | Writer collects all referenced IDs during the write pass, generates stubs in same call |
| Warning report filing | `src/ironspec/vault/writer.py` | -- | One report per call; writer aggregates warnings and files in reports/ subdir |
| Cross-tool provenance detection | `src/ironspec/parsers/_provenance.py` | called by gsd.py + speckit.py | Footer parsing is parser-side; vault writer only stores what parser already populated |
| GSD convention file parsing | `src/ironspec/parsers/_conventions.py` | integrated into gsd.py `parse_gsd_project()` | Convention discovery is a parse-time decision, not vault-time |
| Idempotency (hash comparison) | `src/ironspec/vault/writer.py` | reuses `file_checksum()` from `_registry.py` | Same SHA-256 pattern already established |
| Dataview query validation | `tests/test_vault_queries.py` | `tests/fixtures/vault/` static fixture | Python tests verify frontmatter structure; no live Obsidian |
| CLI wiring (`ironspec vault write`) | `src/ironspec/cli/` | -- | Thin click command, delegates to `write_to_vault()` |

---

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pydantic | 2.13.1 [VERIFIED: pip show] | IRNode models already in use | Already the model layer; no new dep |
| ruamel.yaml | 0.19.1 [VERIFIED: pip show] | Frontmatter write via `write_frontmatter()` | Already in `src/ironspec/io/frontmatter.py`; round-trip safe |
| pathlib | stdlib | Path resolution, symlink check via `.resolve()` | `Path.resolve()` follows symlinks; critical for D-15 |
| hashlib | stdlib | SHA-256 for idempotency comparison | Already used in `_registry.py` via `file_checksum()` |
| pytest | 9.0.3 [VERIFIED: pip show] | Test vault assertions | Already the test framework |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| click | 8.1+ [VERIFIED: pyproject.toml dep] | CLI wiring for `ironspec vault write` | Adds `vault` subcommand group to existing CLI |
| dataclasses | stdlib | `VaultWriteResult` return type | Matches `EmitResult` pattern; no new dep |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `Path.resolve()` for symlink check | `os.path.realpath()` | `Path.resolve()` is the modern Python 3.6+ approach; equivalent but more readable |
| SHA-256 hash for idempotency | mtime comparison | SHA-256 is content-based; mtime can lie on copy/restore. SHA-256 matches existing `file_checksum()` |
| Static fixture vault in `tests/fixtures/vault/` | Generating vault in `tmp_path` | Static fixtures are versionable and reviewable; generated fixtures are harder to inspect |

**Installation:** No new dependencies. All required libraries are already in `pyproject.toml` or stdlib.

---

## Architecture Patterns

### System Architecture Diagram

```
parse_gsd_project() / parse_speckit_project()
         |
         | list[AnyIRNode]  (includes cross-tool provenance via _provenance.py footer-read)
         v
write_to_vault(nodes, vault_path, project)
         |
         |-- assert_vault_access(path) -----> VaultAccessError (on violation)
         |
         |-- route_node(node) ------------> vault path per node type
         |       |
         |       |-- SpecNode/PhaseNode/PlanNode/TaskNode  -> specs/{project}/{id}.md
         |       |-- ConstitutionNode                      -> specs/{project}/constitutions/{id}.md
         |       |-- ContextNode (raw_import=True)         -> specs/{project}/imports/raw/{id}.md
         |       |-- ContextNode (other)                   -> specs/{project}/{id}.md
         |
         |-- render_body(node) -----------> markdown with [[wikilinks]] in relationship sections
         |
         |-- collect_all_referenced_ids() -> set of IDs referenced in edges
         |-- diff against existing vault files
         |       |-- hash match: skip (idempotent)
         |       |-- hash mismatch: overwrite, record in files_written
         |
         |-- generate_stubs(missing_ids) -> stub .md files in specs/{project}/
         |
         |-- aggregate_warnings() --------> one WarningReport if any warnings
         |       |
         |       +-> specs/{project}/reports/warn-report-{timestamp}.md
         |
         v
VaultWriteResult(files_written, files_skipped, stubs_created, warnings)
```

### Recommended Project Structure
```
src/ironspec/
├── vault/
│   ├── __init__.py          # exports write_to_vault, VaultWriteResult, VaultAccessError
│   ├── writer.py            # write_to_vault(), assert_vault_access(), route_node(), render_body()
│   └── stub.py              # generate_stub() for missing dependency targets
├── parsers/
│   ├── _provenance.py       # NEW: parse_provenance_footer() for cross-tool re-import
│   ├── _conventions.py      # NEW: parse_convention_files() for GSD convention sources
│   ├── gsd.py               # EXTENDED: call _conventions.py in parse_gsd_project()
│   └── ...                  # existing modules unchanged
└── cli/
    ├── __init__.py          # EXTENDED: add vault command group
    └── vault.py             # NEW: `ironspec vault write` click command
tests/
├── fixtures/
│   └── vault/               # NEW: static test vault directory
│       ├── specs/
│       │   └── ironspec/    # real nodes from this project
│       │       ├── imports/raw/
│       │       ├── constitutions/
│       │       └── reports/
│       └── synthetic/       # synthetic edge-pattern nodes
├── test_vault_writer.py     # NEW: write_to_vault() unit + integration tests
├── test_vault_queries.py    # NEW: Dataview query frontmatter assertion tests
└── test_vault_boundary.py   # NEW: VaultAccessError tests
```

### Pattern 1: Vault Path Routing

**What:** Each node type maps deterministically to a vault path under `specs/{project}/`.
**When to use:** Every node in the write_to_vault() pass.

```python
# Source: CONTEXT.md D-09, verified against existing templates
def route_node(node: IRNode, vault_path: Path, project: str) -> Path:
    """Map an IR node to its vault file path."""
    base = vault_path / "specs" / project
    if _is_raw_import(node):
        return base / "imports" / "raw" / f"{node.id}.md"
    if node.type == "constitution":
        return base / "constitutions" / f"{node.id}.md"
    # All other types: spec, phase, plan, task, context, research
    return base / f"{node.id}.md"
```

### Pattern 2: Dual-representation Wikilinks (D-10)

**What:** Relationship edges appear in both frontmatter arrays (for Dataview) and as `[[wikilinks]]` in body sections (for graph view and human readers).
**When to use:** All relationship fields: depends_on, derived_from, governed_by, supersedes, related.

```python
# Source: CONTEXT.md D-10, verified against obsidian/templates/ir-spec-node.md
def render_relationships(node: IRNode) -> str:
    """Render relationship section with wikilinks."""
    lines = []
    if node.depends_on:
        lines.append("## Dependencies\n")
        for dep_id in node.depends_on:
            lines.append(f"- [[{dep_id}]]")
    if node.derived_from:
        lines.append(f"\n**Derived from:** [[{node.derived_from}]]")
    if node.supersedes:
        lines.append(f"**Supersedes:** [[{node.supersedes}]]")
    if hasattr(node, 'governed_by') and node.governed_by:
        lines.append("\n**Governed by:**")
        for gov_id in node.governed_by:
            lines.append(f"- [[{gov_id}]]")
    return "\n".join(lines)
```

### Pattern 3: Vault Boundary Enforcement (D-15)

**What:** Resolve paths to absolute with symlinks followed, then assert prefix is `$VAULT_PATH/specs/`.
**When to use:** Called before every `Path.write_text()` in the writer.

```python
# Source: CONTEXT.md D-15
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

### Pattern 4: Idempotency via Content Hash (D-13)

**What:** Compute SHA-256 of the content string that would be written, compare against existing file hash, skip if equal.
**When to use:** Before every file write in the writer.

```python
# Source: CONTEXT.md D-13, pattern from src/ironspec/parsers/_registry.py
import hashlib

def _content_hash(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8")).hexdigest()

def write_if_changed(path: Path, content: str, vault_path: Path) -> bool:
    """Write content to path if it differs from existing content.

    Returns True if file was written, False if skipped.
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

### Pattern 5: Cross-tool Provenance Footer Parsing (D-03)

**What:** Both parsers call `parse_provenance_footer()` on the source file content during re-import. If a footer is found, the parser populates `supersedes` and (if `origin_id` is absent on the found node) `origin_id`.
**When to use:** In `parse_gsd_project()` and `parse_speckit_project()` when reading any `.md` file that may have been previously emitted by IronSpec.

The provenance footer format (already written by emitters):
```
---
*IronSpec Provenance: source_tool={source_tool}, node={node_id}, schema={schema_version}*
```

```python
# Source: CONTEXT.md D-03, src/ironspec/emitters/gsd.py PROVENANCE_TEMPLATE
import re

_PROVENANCE_RE = re.compile(
    r"\*IronSpec Provenance: source_tool=(\S+), node=(\S+), schema=(\S+)\*"
)

def parse_provenance_footer(content: str) -> dict | None:
    """Extract provenance metadata from emitted file content.

    Returns dict with source_tool, node_id, schema_version
    or None if no footer present.
    """
    match = _PROVENANCE_RE.search(content)
    if not match:
        return None
    return {
        "source_tool": match.group(1).rstrip(","),
        "node_id": match.group(2).rstrip(","),
        "schema_version": match.group(3),
    }
```

### Pattern 6: Stub Node Generation (D-11)

**What:** For every ID referenced in relationship fields that has no corresponding vault file, generate a minimal stub note.
**When to use:** After all real nodes are written; collect all referenced IDs, find gaps, write stubs.

```python
# Source: CONTEXT.md D-11
def generate_stub(node_id: str, vault_path: Path, project: str) -> Path:
    """Write a minimal stub note for a missing dependency target."""
    stub_path = vault_path / "specs" / project / f"{node_id}.md"
    metadata = {
        "id": node_id,
        "title": f"[Stub] {node_id}",
        "type": "spec",
        "status": "stub",
        "schema_version": CURRENT_SCHEMA_VERSION,
    }
    body = (
        "\n# [Stub] {}\n\n"
        "This node is referenced as a dependency but has not been imported yet.\n"
    ).format(node_id)
    # Note: write_frontmatter() from io/frontmatter.py handles the YAML header
    write_frontmatter(stub_path, metadata, body)
    return stub_path
```

### Anti-Patterns to Avoid

- **Splitting path logic across modules:** All `vault_path / "specs" / ...` path arithmetic must live in `src/ironspec/vault/writer.py`. Scattered path construction in caller code defeats boundary enforcement.
- **Writing without `assert_vault_access`:** Every path passed to `Path.write_text()` or `write_frontmatter()` must first pass through the boundary check. Even "safe-looking" paths must be checked in case the vault_path itself contains symlinks.
- **Comparing mtime for idempotency:** mtime is unreliable on git checkouts, copy operations, and file restores. Always compare content hashes.
- **Generating wikilinks only in body OR only in frontmatter:** Dataview queries read frontmatter arrays. Obsidian graph view reads inline `[[wikilinks]]`. Both are required (D-10).
- **StatusEnum lacks `stub`:** The current `StatusEnum` in `base.py` does not include `stub`. Stub nodes set `status="stub"` as a string; do not add `stub` to `StatusEnum` (that would tighten validation in ways that may break other nodes). Either allow string-only for stubs or add a `VaultStubNode` that bypasses strict validation.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| YAML frontmatter write | Custom YAML serializer | `write_frontmatter()` in `src/ironspec/io/frontmatter.py` | Round-trip preserving, already tested; ruamel.yaml handles edge cases |
| Content hash | Custom checksum function | `file_checksum()` in `src/ironspec/parsers/_registry.py` | Already SHA-256, already tested, reuse pattern |
| Markdown body rendering | Jinja2 or template engine | Direct Python string construction | Templates are simple enough; adding Jinja2 is new dependency overhead for no benefit |
| Path safety | os.path gymnastics | `Path.resolve().relative_to()` stdlib pattern | This is the correct Python 3 approach; no custom path library needed |
| Dataview "testing" | Running a headless Obsidian instance | Python tests that verify frontmatter field presence and wikilink strings | Live Obsidian in CI is impractical; static vault + Python assertions verify the contracts that Dataview queries depend on |

**Key insight:** This phase has no new external dependencies. Every building block exists in the codebase already. The vault writer is an integration module, not a new technology.

---

## Runtime State Inventory

This phase does not involve renaming, migration, or rebrand. It adds new files. No runtime state inventory is required.

---

## Common Pitfalls

### Pitfall 1: StatusEnum Rejects "stub"

**What goes wrong:** `VaultStubNode` or any attempt to write a stub via `SpecNode(status="stub")` will fail Pydantic validation because `StatusEnum` does not include `stub`.
**Why it happens:** `StatusEnum` in `base.py` has 6 values: draft, ready, in_progress, blocked, done, deprecated. Stubs are vault-layer artifacts, not true IR nodes.
**How to avoid:** Write stubs directly using `write_frontmatter()` with a plain dict, bypassing Pydantic model construction. Or define a `VaultStubNode` as a standalone dataclass outside the IR model hierarchy. Do not add `stub` to `StatusEnum`.
**Warning signs:** `ValidationError` mentioning `status` field during stub generation.

### Pitfall 2: Dataview FROM Path Mismatch

**What goes wrong:** All 25+ pre-written Dataview queries use `FROM "specs/"`. With D-09 per-project subdirectories, nodes live at `specs/{project}/`. A query with `FROM "specs/"` will find everything across all projects, which is correct for cross-project queries but wrong for per-project filters.
**Why it happens:** The existing query library was written before per-project subdirectories were decided.
**How to avoid:** Adjust Dataview queries to support either `FROM "specs/{project}/"` (project-scoped) or `FROM "specs/"` (global). The test vault should test both patterns. Document the adjustment in `queries/dataview-queries.md`.
**Warning signs:** Test vault queries returning nodes from the wrong project, or returning no results because the path doesn't match.

### Pitfall 3: Symlink Escape Through Vault Path Itself

**What goes wrong:** If `$VAULT_PATH` is itself a symlink (e.g., `~/vault -> /Volumes/external/vault`), then `Path.resolve()` on `vault_path` and on the write target may both resolve correctly but the comparison logic fails if only one is resolved.
**Why it happens:** Partial resolution -- resolving the write target but not the vault base, or vice versa.
**How to avoid:** In `assert_vault_access`, call `.resolve()` on BOTH `vault_path` and the target path before the `relative_to()` check. The pattern in D-15 is correct.
**Warning signs:** Writes succeeding outside the vault when tested with a symlinked vault path.

### Pitfall 4: origin_id Field Not on IRNode

**What goes wrong:** D-01 specifies an `origin_id` field for cross-tool provenance, but `IRNode` in `base.py` has no such field. Naively adding it to a node's frontmatter via `extensions` works but loses Pydantic type safety and makes it invisible to queries.
**Why it happens:** `origin_id` was decided in Phase 5 context but the models were finalized in Phase 2.
**How to avoid:** Add `origin_id: Optional[str] = None` to `IRNode.base.py` before writing the provenance-detection code. This is a backward-compatible additive change (minor schema version bump is optional at 0.x level per the versioning policy).
**Warning signs:** KeyError or attribute access failures when vault writer tries to read `node.origin_id`.

### Pitfall 5: Wikilink Target Includes File Extension

**What goes wrong:** Obsidian wikilinks work as `[[node-id]]` not `[[node-id.md]]`. Including `.md` creates a broken link that points to a file named literally `node-id.md.md`.
**Why it happens:** Code that derives the wikilink from the file path (e.g., `f"[[{path.name}]]"`) includes the extension.
**How to avoid:** Always derive wikilinks from the node `id` field, not from the file path. Convention: vault file name == node id + `.md`, wikilink target == node id.
**Warning signs:** Graph view shows broken links; Dataview `link()` calls return None.

### Pitfall 6: Convention File Parser Produces ConstitutionNode Without `governed_by` Wiring

**What goes wrong:** The GSD convention file parser creates a `ConstitutionNode` but the IR spec nodes that should reference it via `governed_by` are not updated to point at it.
**Why it happens:** The parser creates the ConstitutionNode in isolation; there is no second pass to wire `governed_by` edges onto the SpecNode or PhaseNodes.
**How to avoid:** After creating the ConstitutionNode in `parse_gsd_project()`, add a post-processing pass that sets `governed_by` on the top-level SpecNode (at minimum). Phase 5 scope is producing the ConstitutionNode and wiring the vault edge; full governed_by propagation can be conservative (SpecNode only) at this stage.
**Warning signs:** ConstitutionNode exists in vault but no nodes link to it via `governed_by`; Dataview governed_by queries return empty results.

### Pitfall 7: Provenance Footer Regex Against Non-IronSpec Files

**What goes wrong:** The footer parser regex matches false positives in files that happen to contain the literal string `*IronSpec Provenance:` in body text (e.g., documentation files about IronSpec itself).
**Why it happens:** Regex searches the full file content.
**How to avoid:** Restrict footer parsing to the last N lines of the file (e.g., last 10 lines), since footers are always appended at the end. This reduces false positive surface area significantly.
**Warning signs:** Spurious `supersedes` edges generated from documentation imports.

---

## Code Examples

### write_to_vault Signature (D-12)

```python
# Source: CONTEXT.md D-12
from dataclasses import dataclass, field
from pathlib import Path
from ironspec.models import AnyIRNode
from ironspec.models.warnings import EmitWarning

@dataclass
class VaultWriteResult:
    files_written: list[str] = field(default_factory=list)
    files_skipped: list[str] = field(default_factory=list)
    stubs_created: list[str] = field(default_factory=list)
    warnings: list[EmitWarning] = field(default_factory=list)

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
    ...
```

### Warning Report Filing (D-14)

```python
# Source: CONTEXT.md D-14, obsidian/templates/warning-report-and-emit-record.md
def _write_warning_report(
    all_warnings: list,
    vault_path: Path,
    project: str,
    timestamp: str,
) -> Path:
    """Write aggregated warning report to specs/{project}/reports/."""
    errors = [w for w in all_warnings if w.get("severity") == "error"]
    warns = [w for w in all_warnings if w.get("severity") == "warn"]
    infos = [w for w in all_warnings if w.get("severity") == "info"]

    report_id = f"warn-report-{timestamp}"
    report_path = vault_path / "specs" / project / "reports" / f"{report_id}.md"
    metadata = {
        "id": report_id,
        "type": "warning-report",
        "generated_at": timestamp,
        "total_errors": len(errors),
        "total_warnings": len(warns),
        "total_info": len(infos),
    }
    body = _render_warning_report_body(errors, warns, infos)
    assert_vault_access(report_path, vault_path)
    write_frontmatter(report_path, metadata, body)
    return report_path
```

### Test Vault Assertion Pattern (D-16)

```python
# Source: CONTEXT.md D-16, verified against tests/conftest.py patterns
import pytest
from pathlib import Path
from ironspec.io.frontmatter import read_frontmatter

FIXTURE_VAULT = Path(__file__).parent / "fixtures" / "vault"

def test_depends_on_wikilinks_in_body():
    """Verify depends_on edges render as [[wikilinks]] in body."""
    node_path = FIXTURE_VAULT / "specs" / "ironspec" / "feat-auth-001.md"
    fm, body = read_frontmatter(node_path)
    assert "feat-base-001" in fm.get("depends_on", [])
    assert "[[feat-base-001]]" in body

def test_raw_import_in_correct_path():
    """Verify raw imports are filed under imports/raw/."""
    raw_dir = FIXTURE_VAULT / "specs" / "ironspec" / "imports" / "raw"
    assert raw_dir.is_dir()
    raw_files = list(raw_dir.glob("*.md"))
    assert len(raw_files) >= 1

def test_constitution_in_constitutions_dir():
    """Verify ConstitutionNodes are filed under constitutions/."""
    const_dir = FIXTURE_VAULT / "specs" / "ironspec" / "constitutions"
    assert const_dir.is_dir()
    const_files = list(const_dir.glob("*.md"))
    assert len(const_files) >= 1
```

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Cross-tool provenance as separate infrastructure | Footer-based discovery (D-03) | Phase 5 context 2026-04-18 | No new files/flags; re-uses footer already written by emitters |
| GSD never creates ConstitutionNodes | Convention files produce ConstitutionNodes (D-04/D-06) | Phase 5 context 2026-04-18 | GSD projects can now have governance nodes in the vault |
| Single vault flat directory `specs/` | Per-project subdirectories `specs/{project}/` (D-09) | Phase 5 context 2026-04-18 | Dataview queries need `FROM "specs/{project}/"` scoping |

**Deprecated/outdated:**
- Dataview queries with `FROM "specs/"` only: now need to handle `FROM "specs/{project}/"` variant for project-scoped views. The existing `queries/dataview-queries.md` is still correct for global views but needs project-scoped variants added.

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | `status="stub"` as a plain string bypasses Pydantic validation because `IRNode.status` is typed as `str` (not `StatusEnum`) | Pitfall 1 | Stub generation fails if `status` field secretly validates against enum; fix: check `base.py` and write a test first |
| A2 | `Path.resolve()` follows symlinks on macOS (darwin) | Pattern 3 | Symlink escapes not caught; verify with a symlink test case in `test_vault_boundary.py` |
| A3 | `PROVENANCE_TEMPLATE` format is stable and has not changed since Phase 3 | Pattern 5 | Footer regex fails to match; verify against `src/ironspec/emitters/gsd.py` `PROVENANCE_TEMPLATE` before writing `_provenance.py` |

**If this table is empty:** All claims in this research were verified or cited -- no user confirmation needed.

Note: A1 requires a one-line verification before implementing stubs: check if `IRNode.status` in `base.py` is typed as `str` or uses `StatusEnum` as a Pydantic type constraint. Current code inspection shows `status: str = "draft"` (line 51 of `base.py`) confirming `str` type -- so `status="stub"` will not fail validation. [VERIFIED: src/ironspec/models/base.py line 51]

---

## Open Questions

1. **Dataview query FROM path adjustment**
   - What we know: Existing queries use `FROM "specs/"`. D-09 adds `specs/{project}/` subdirectory.
   - What's unclear: Should queries/dataview-queries.md be updated in-place with `FROM "specs/{project}/"` variants, or should a new `queries/dataview-queries-per-project.md` be added?
   - Recommendation: Update in-place with a note that `{project}` is a placeholder. Claude's Discretion area per CONTEXT.md.

2. **VaultWriteResult warnings field type**
   - What we know: D-12 lists `warnings` as a return field. EmitWarning exists and is appropriate.
   - What's unclear: Should warnings be `list[EmitWarning]` (typed) or `list[dict]` (matches how warnings are stored on nodes)?
   - Recommendation: Use `list[EmitWarning]` for consistency with existing EmitResult.warnings type in emitters.

3. **GSD convention file: how much to parse**
   - What we know: D-04 says parse warnings note lossy mapping. D-08 says detection but not parsing by default.
   - What's unclear: What constitutes a "parsed" ConstitutionNode from CLAUDE.md vs a stub ConstitutionNode? At minimum: extract `principles` list from bullet points.
   - Recommendation: Reuse the speckit `_constitution.py` principle-extraction pattern. Any `##` heading block with bullet-point content maps to a principle. Non-conforming content attaches a `gsd.convention_unstructured` parse warning.

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python | All | Yes | 3.14.3 | -- |
| pytest | Tests | Yes | 9.0.3 | -- |
| pydantic | Models | Yes | 2.13.1 | -- |
| ruamel.yaml | Frontmatter I/O | Yes | 0.19.1 | -- |
| click | CLI wiring | Yes | in pyproject.toml deps | -- |
| Obsidian (live) | VALT-07 validation | N/A | -- | Static fixture vault + Python assertions (D-16) |

**Missing dependencies with no fallback:** None.
**Missing dependencies with fallback:** Live Obsidian -- D-16 resolves this with static fixture tests.

---

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.3 |
| Config file | `pyproject.toml` `[tool.pytest.ini_options]` |
| Quick run command | `pytest tests/test_vault_writer.py -x -q` |
| Full suite command | `pytest tests/ -x -q` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| VALT-01 | Raw imports filed to `specs/{project}/imports/raw/` | unit | `pytest tests/test_vault_writer.py::test_raw_import_routing -x` | No -- Wave 0 |
| VALT-02 | IR spec nodes filed to `specs/{project}/` | unit | `pytest tests/test_vault_writer.py::test_spec_node_routing -x` | No -- Wave 0 |
| VALT-03 | Constitution nodes filed to `specs/{project}/constitutions/` | unit | `pytest tests/test_vault_writer.py::test_constitution_routing -x` | No -- Wave 0 |
| VALT-04 | Wikilinks for all relationship edges | unit | `pytest tests/test_vault_writer.py::test_wikilinks_rendered -x` | No -- Wave 0 |
| VALT-05 | Stubs generated for missing dependency targets | unit | `pytest tests/test_vault_writer.py::test_stub_generation -x` | No -- Wave 0 |
| VALT-06 | VaultAccessError on writes outside specs/ | unit | `pytest tests/test_vault_boundary.py -x` | No -- Wave 0 |
| VALT-07 | 25+ Dataview queries return correct results | integration | `pytest tests/test_vault_queries.py -x` | No -- Wave 0 |
| VALT-08 | Warning report filed when warnings exist | unit | `pytest tests/test_vault_writer.py::test_warning_report -x` | No -- Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/test_vault_writer.py tests/test_vault_boundary.py -x -q`
- **Per wave merge:** `pytest tests/ -x -q`
- **Phase gate:** Full suite green before `/gsd-verify-work`

### Wave 0 Gaps
- [ ] `tests/test_vault_writer.py` -- covers VALT-01 through VALT-05, VALT-08
- [ ] `tests/test_vault_boundary.py` -- covers VALT-06 with symlink test cases
- [ ] `tests/test_vault_queries.py` -- covers VALT-07 against static fixture vault
- [ ] `tests/fixtures/vault/` -- static test vault with real + synthetic nodes (D-17)

---

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | No | -- |
| V3 Session Management | No | -- |
| V4 Access Control | Yes -- vault boundary | `assert_vault_access()` + `Path.resolve()` prefix check |
| V5 Input Validation | Yes -- node IDs used in file paths | Validate node.id matches `[a-z0-9-]+` before using as filename |
| V6 Cryptography | No -- SHA-256 is for idempotency, not security | stdlib hashlib |

### Known Threat Patterns for this stack

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Path traversal via node.id containing `../` | Tampering | Validate node.id against `[a-z0-9-]+` before constructing path; `assert_vault_access()` catches even valid-looking IDs that escape via vault_path symlinks |
| Symlink escape through vault_path | Elevation of Privilege | `Path.resolve()` on both vault_path and write target before `relative_to()` check |
| Malicious provenance footer injected into a source file | Spoofing | Footer parser only reads the last N lines; validate that the extracted node_id exists in current registry before trusting it for supersedes |

---

## Sources

### Primary (HIGH confidence)
- `src/ironspec/models/base.py` -- IRNode field types and validators; confirmed `status: str` (not enum constraint)
- `src/ironspec/io/frontmatter.py` -- `write_frontmatter()` API and `read_frontmatter()` return contract
- `src/ironspec/parsers/_registry.py` -- `file_checksum()` and `create_raw_import()` patterns
- `src/ironspec/emitters/gsd.py` -- `PROVENANCE_TEMPLATE` format, `build_provenance_footer()`, `EmitResult` pattern
- `obsidian/templates/ir-spec-node.md` -- dual-representation wikilink pattern (frontmatter + body)
- `obsidian/templates/raw-import-node.md` -- raw import vault structure
- `obsidian/templates/warning-report-and-emit-record.md` -- warning report frontmatter schema
- `queries/dataview-queries.md` -- all 25+ query contracts; `FROM "specs/"` path assumption
- `.planning/phases/05-vault-dag-wiring/05-CONTEXT.md` -- all locked decisions D-01 through D-17
- `tests/conftest.py` -- established test fixture patterns

### Secondary (MEDIUM confidence)
- `docs/ir-schema.md` -- edge type definitions (depends-on, derived-from, related, supersedes, governed-by)
- `.planning/REQUIREMENTS.md` -- VALT-01 through VALT-08 requirement descriptions
- `.planning/STATE.md` -- historical decisions affecting this phase (Phase 3/4 cross-tool deferred)

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- all libraries already in use; no new dependencies
- Architecture: HIGH -- vault writer is additive integration over verified building blocks
- Pitfalls: HIGH -- derived from direct code inspection of existing models and patterns
- Cross-tool provenance: HIGH -- footer format verified in emitters/gsd.py
- Dataview query contracts: MEDIUM -- queries verified in queries/dataview-queries.md but FROM path adjustment is Claude's discretion

**Research date:** 2026-04-18
**Valid until:** 2026-06-01 (stable stack; no external dependencies that change)
