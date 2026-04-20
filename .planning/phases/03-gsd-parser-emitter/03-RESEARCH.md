# Phase 3: GSD Parser & Emitter - Research

**Researched:** 2026-04-02
**Domain:** GSD markdown parsing, XML-in-markdown extraction, IR node tree construction, round-trip fidelity testing
**Confidence:** HIGH

## Summary

Phase 3 builds the GSD parser and emitter for the ironspec package. The parser walks a `.planning/` directory structure (ROADMAP.md + phase directories with PLAN.md, CONTEXT.md, RESEARCH.md, SUMMARY.md, VERIFICATION.md, VALIDATION.md, DISCUSSION-LOG.md) and produces a hierarchical IR node tree: SpecNode (project-level) -> PhaseNodes -> PlanNodes -> TaskNodes, plus ContextNodes and ResearchNodes for auxiliary files. The emitter reverses this: given an IR node tree, it reconstructs a `.planning/` directory with ROADMAP.md and rich PLAN.md files including XML `<task>` blocks.

The technical challenge is threefold: (1) parsing diverse markdown structures into typed IR nodes with zero silent field drops, (2) extracting XML `<task>` blocks embedded in markdown PLAN.md files without false positives from code blocks, and (3) building a reusable round-trip test harness that Phase 4 can reuse for SpecKit.

All node types (SpecNode, PhaseNode, PlanNode, TaskNode, ContextNode, ResearchNode) and the warning system (ParseWarning, EmitWarning) are already implemented in `src/ironspec/models/`. The frontmatter I/O module (`src/ironspec/io/frontmatter.py`) handles YAML read/write with round-trip preservation. The parser and emitter are new modules that consume and produce these existing types.

**Primary recommendation:** Structure as four implementation stages: (1) parser core with ROADMAP + phase directory walking, (2) PLAN.md parsing with XML task extraction, (3) emitter producing ROADMAP.md and rich PLAN.md, (4) round-trip test harness + Gate 2 execution on 5 real specs. Raw import creation, drift detection, and supersedes chain integrate into the parser at stage 1.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** ROADMAP.md overview/milestones -> SpecNode (reuse existing type, not a new ProjectNode). SpecNode.children references PhaseNodes. source_tool=gsd.
- **D-02:** Each phase entry in ROADMAP.md + its phase directory -> PhaseNode. PhaseNode.children references PlanNodes, ContextNodes, ResearchNodes, and other child nodes from that directory.
- **D-03:** Each PLAN.md -> PlanNode. Each `<task>` XML block inside PLAN.md -> TaskNode. Parse XML structure directly (not markdown sections). PlanNode.children references TaskNodes.
- **D-04:** CONTEXT.md -> ContextNode, RESEARCH.md -> ResearchNode, DISCUSSION-LOG.md -> ContextNode with opaque body content (don't parse internal Q&A structure).
- **D-05:** Execution artifacts (SUMMARY.md, VERIFICATION.md, VALIDATION.md, UAT.md) -> ContextNodes. These are included in the parse, not skipped.
- **D-06:** Wave metadata (wave number, depends_on, autonomous flag) from PLAN.md frontmatter -> extensions.gsd on PlanNode. Preserved for round-trip.
- **D-07:** Round-trip fidelity covers ALL parsed fields AND directory structure -- not just goal, acceptance_criteria, and constraints. Every field the parser extracts must survive the round-trip.
- **D-08:** Directory structure: semantic equivalence. Correct structure and content, but naming may differ slightly (e.g., slug variations). Not byte-exact filename reproduction.
- **D-09:** Round-trip diff method: structured field diff. Re-parse the emitted output, compare IR node trees field-by-field. Every field difference must be explained by a parse_warning or emit_warning.
- **D-10:** Round-trip test harness: reusable utility in the ironspec package (e.g., `ironspec.testing.round_trip`). Parser-agnostic -- takes (parse_fn, emit_fn, source_dir) and returns diff report. Phase 4 reuses it for SpecKit.
- **D-11:** One raw import node per source file (ROADMAP.md, each PLAN.md, each CONTEXT.md, etc.). Each has its own SHA-256 checksum. Drift detection is per-file.
- **D-12:** Raw import nodes store full verbatim content in the body. Complete provenance -- original is reconstructable from the raw import alone.
- **D-13:** 5 real GSD specs from a mix of sources: this project's `.planning/`, acme-platform `.planning/`, and open-source GSD repos. Goal is structural variety (different phase counts, completion states, auxiliary file presence).
- **D-14:** Provenance footer only (EMIT-04 attribution). Footer includes source_tool, IR node ID, schema_version. Satisfies EMIT-06 at best-effort level. Machine-readable cross-tool lineage deferred to vault layer (Phase 5).
- **D-15:** Two-level API: `parse_gsd_project(root: Path) -> list[AnyIRNode]` for full project parse, and `parse_gsd_phase(phase_dir: Path) -> list[AnyIRNode]` for single-phase incremental parse. Phase 4 mirrors this pattern. Phase 6 (skill) calls the project-level entry point.
- **D-16:** Supersedes triggers on checksum diff only. Compare source file checksum against existing raw import. If different -> new raw import + new IR nodes with supersedes links. If same -> skip (idempotent re-parse).
- **D-17:** Prior raw import lookup via registry/index file (JSON or YAML). Maps source paths to latest raw import node IDs and checksums. Faster than directory scanning.
- **D-18:** Full ROADMAP.md reconstruction from SpecNode + PhaseNodes: overview from SpecNode.context, milestones section, phase entries with goals/deps/success criteria/plans, progress table.
- **D-19:** Rich PLAN.md format from PlanNode + TaskNodes + extensions.gsd: reconstruct frontmatter (wave, depends_on, autonomous), XML `<task>` blocks, and verification sections. Not the simplified emitter spec template.
- **D-20:** Partial extraction on malformed files. Extract whatever fields are parseable, create a node with partial data, attach parse_warnings explaining what's missing. No fail-fast on bad files -- return maximum information.
- **D-21:** High confidence only for auto-detection. All three indicators required: .planning/ROADMAP.md exists + .planning/phases/ directory exists + at least one PLAN.md under phases/. Partial indicators return low confidence without auto-parsing.

### Claude's Discretion
- Internal package layout for parsers/emitters (e.g., `src/ironspec/parsers/gsd.py`, `src/ironspec/emitters/gsd.py`)
- Registry/index file format and location
- Round-trip test utility API details
- How to handle GSD-specific markdown formatting variations across projects
- Whether to update `docs/parser-gsd.md` and `docs/emitters.md` to reflect hierarchical parsing decisions

### Deferred Ideas (OUT OF SCOPE)
- W3C PROV-DM compliant provenance model for cross-tool lineage -- Phase 5+ research
- Machine-readable cross-tool provenance markers in emitted files -- deferred to vault layer
- Markdown AST parsing vs regex for structural extraction -- researcher evaluates for Phase 3, but a deeper investment in AST parsing is a v2 concern
- CLI `translate` and `emit` subcommand wiring -- Phase 3 keeps these as stubs per user decision
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PARS-01 | GSD parser extracts one IR node per phase from ROADMAP.md + phase directories | Parser core: ROADMAP.md regex extraction + directory walking. PhaseNode per phase entry, children populated from phase dir contents. |
| PARS-03 | Parsers detect feature boundaries automatically (heading structure, directory layout) | Auto-detection via D-21: three-indicator heuristic on `.planning/` structure. Phase boundaries from ROADMAP.md h3 headings + phase directory naming convention. |
| PARS-04 | Raw import node created before IR node on every parse, with SHA-256 checksum | One raw import per source file (D-11). SHA-256 via `hashlib.sha256()`. Raw import stores verbatim content (D-12). |
| PARS-05 | Every unmapped source field produces an explicit parse_warning (no silent drops) | ParseWarning model already exists. Warning taxonomy from `docs/parser-gsd.md` (8 types) extended for hierarchical parsing. |
| PARS-06 | Auto-detection identifies source tool by directory structure with confidence score | Three-indicator check (D-21): ROADMAP.md + phases/ dir + PLAN.md presence. Returns `{tool: "gsd", confidence: "high"|"low"}`. |
| PARS-07 | Drift detection compares source file checksum against raw import node checksum | Per-file checksum comparison (D-16). Registry/index file maps paths to checksums (D-17). |
| PARS-08 | Constitution node created from SpecKit constitution.md; GSD does not fabricate constitutions | GSD parser must NOT create ConstitutionNode. If `.planning/` has no constitution, none is fabricated. Emit parse_warning if governance content detected but no constitution source. |
| PARS-09 | Re-parse of modified source creates new raw import + new IR node with supersedes link | Checksum-triggered (D-16). New raw import + new IR nodes with `supersedes` pointing to prior node IDs. Registry update. |
| EMIT-01 | GSD emitter produces valid PLAN.md structure from IR node | Rich PLAN.md reconstruction (D-19): frontmatter + XML `<task>` blocks + verification sections. |
| EMIT-03 | Emitters generate emit_warnings for fields that can't be expressed in target format | EmitWarning model exists. GSD-specific warnings from `docs/emitters.md` (4 types) extended for hierarchical emission. |
| EMIT-04 | Emitted files carry IronSpec provenance attribution footer | Markdown footer: source_tool, IR node ID, schema_version (D-14). |
| EMIT-05 | Emitters are read-only against IR documents (never modify source IR) | Emitter receives `list[AnyIRNode]` and `output_path`, writes to filesystem, returns `EmitResult`. No mutation of input nodes. |
| EMIT-06 | Cross-tool provenance marker written to emitted output (best-effort, for re-import lineage) | Satisfied via provenance footer (D-14). Footer includes enough info for re-import to trace lineage. Machine-readable markers deferred to vault layer. |
| TRIP-01 | GSD -> IR -> GSD round-trip is lossless (goal, acceptance_criteria, constraints identical) | D-07 expands scope beyond these three fields to ALL parsed fields. Round-trip test harness (D-10) verifies field-by-field. |
| TRIP-03 | 5 real GSD specs pass Gate 2 round-trip diff checklist | D-13: mix from this project, acme-platform, and open-source repos. Test harness produces structured diff report. |
| TRIP-05 | Every diff between IR v1 and IR v2 is explained by a parse_warning or emit_warning | D-09: structured field diff with mandatory explanation. Unexplained diffs are test failures. |
</phase_requirements>

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pydantic | 2.12.4 | IR node models (already installed) | Project foundation; all node types are Pydantic models |
| ruamel.yaml | 0.18.16 | Frontmatter I/O (already installed) | Round-trip YAML preservation; already used by `io/frontmatter.py` |
| click | 8.1+ | CLI framework (already installed) | Already wired for `ironspec` CLI entry point |
| xml.etree.ElementTree | stdlib | XML `<task>` block parsing from PLAN.md | Stdlib; handles the simple XML structure without external deps |
| hashlib | stdlib | SHA-256 checksums for raw import nodes and drift detection | Stdlib; standard for content hashing |
| re | stdlib | Markdown structure extraction (headings, sections, checkboxes) | Stdlib; adequate for GSD markdown conventions |
| pathlib | stdlib | Directory walking and file path handling | Stdlib; already the project convention |
| json | stdlib | Registry/index file for raw import tracking | Stdlib; simple key-value mapping |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pytest | 8.0+ (dev dep) | Test framework | Already configured; all existing tests pass |
| difflib | stdlib | Structured diff for round-trip comparison | Used in round-trip test harness for field-level comparison |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| xml.etree.ElementTree | lxml | lxml is more robust but adds an external dep; ET handles GSD's simple XML fine |
| regex for markdown | markdown-it-py / mistune | AST parsing is more correct but adds external dep and complexity; regex adequate for GSD's predictable structure |
| json for registry | sqlite3 | SQLite is overkill for a path-to-checksum mapping; JSON is human-readable and simple |

**No new dependencies required.** Everything uses the existing project stack (pydantic, ruamel.yaml, click) plus Python stdlib.

## Architecture Patterns

### Recommended Package Layout

```
src/ironspec/
  parsers/
    __init__.py           # Public API: parse_gsd_project, parse_gsd_phase, detect_gsd
    gsd.py                # GSD parser implementation
    _roadmap.py           # ROADMAP.md extraction helpers
    _plan.py              # PLAN.md + XML task extraction helpers
    _registry.py          # Raw import registry (JSON index)
  emitters/
    __init__.py           # Public API: emit_gsd
    gsd.py                # GSD emitter implementation
    _roadmap.py           # ROADMAP.md reconstruction helpers
    _plan.py              # PLAN.md + XML task reconstruction helpers
  testing/
    __init__.py           # Public API: round_trip_test
    round_trip.py         # Parser-agnostic round-trip test harness
  models/                 # (existing)
  io/                     # (existing)
  validate/               # (existing)
  cli/                    # (existing)
```

**Rationale:**
- `parsers/` and `emitters/` are peer packages, mirroring the spec structure. Phase 4 adds `parsers/speckit.py` and `emitters/speckit.py`.
- Private helpers (`_roadmap.py`, `_plan.py`) keep the main parser module focused on orchestration.
- `testing/` is a package within ironspec (not under `tests/`) because the round-trip harness is a reusable utility per D-10, importable by downstream consumers and Phase 4.
- `_registry.py` handles the JSON index file for raw import tracking (D-17).

### Pattern 1: Two-Level Parser API (D-15)

```python
# src/ironspec/parsers/__init__.py

def parse_gsd_project(root: Path) -> list[AnyIRNode]:
    """Parse a full GSD .planning/ directory into an IR node tree.

    Returns: Flat list of all nodes (SpecNode, PhaseNodes, PlanNodes,
    TaskNodes, ContextNodes, ResearchNodes). Parent-child relationships
    encoded via children[] and derived_from fields.
    """
    ...

def parse_gsd_phase(phase_dir: Path) -> list[AnyIRNode]:
    """Parse a single GSD phase directory into IR nodes.

    Used for incremental re-parse of a single phase.
    Does not create the SpecNode (project-level).
    """
    ...

def detect_gsd(root: Path) -> dict:
    """Check if root is a GSD project.

    Returns: {"tool": "gsd", "confidence": "high"|"low"|"none"}
    """
    ...
```

**Key design:** Both functions return a flat `list[AnyIRNode]`. The hierarchy is encoded through `children` fields (list of child node IDs) and `derived_from` (pointer to raw import). This matches the existing flat-DAG-with-edges model from Phase 2 (D-03 in Phase 2 CONTEXT).

### Pattern 2: XML-in-Markdown Task Extraction

```python
import re
import xml.etree.ElementTree as ET

def extract_tasks(plan_body: str) -> list[dict]:
    """Extract <task> blocks from PLAN.md body, ignoring code blocks.

    Strategy:
    1. Strip fenced code blocks (```...```) to avoid false positives
    2. Regex-extract <task>...</task> blocks
    3. Parse each block with xml.etree.ElementTree
    4. Return list of dicts with task attributes and child elements
    """
    # Step 1: Remove code blocks
    code_block_re = re.compile(r'```.*?```', re.DOTALL)
    stripped = code_block_re.sub('', plan_body)

    # Step 2: Extract task blocks
    task_re = re.compile(r'<task\b[^>]*>.*?</task>', re.DOTALL)
    blocks = task_re.findall(stripped)

    tasks = []
    for block in blocks:
        try:
            root = ET.fromstring(block)
            task_data = {
                'type': root.attrib.get('type', 'auto'),
                'tdd': root.attrib.get('tdd', 'false') == 'true',
                'name': _get_text(root, 'name'),
                'files': _get_text(root, 'files'),
                'behavior': _get_text(root, 'behavior'),
                'action': _get_text(root, 'action'),
                'acceptance_criteria': _get_text(root, 'acceptance_criteria'),
                'done': _get_text(root, 'done'),
                'read_first': _get_text(root, 'read_first'),
                'verify': _extract_verify(root),
            }
            tasks.append(task_data)
        except ET.ParseError:
            # Malformed task block -- partial extraction per D-20
            tasks.append({'raw': block, 'parse_error': True})

    return tasks

def _get_text(root: ET.Element, tag: str) -> str | None:
    """Get text content of a child element, or None if missing."""
    elem = root.find(tag)
    return elem.text.strip() if elem is not None and elem.text else None
```

**Verified:** Python 3.13 `xml.etree.ElementTree` successfully parses the actual `<task>` blocks from this project's PLAN.md files. The code-block stripping prevents false positive matches from markdown code examples containing XML.

### Pattern 3: Raw Import Creation (D-11, D-12)

```python
import hashlib
from datetime import datetime, timezone

def create_raw_import(
    source_path: Path,
    project_slug: str,
) -> ContextNode:
    """Create a raw import node for a source file.

    Raw imports are ContextNodes with:
    - type: "context"
    - content: full verbatim file content
    - extensions.gsd.raw_import: True
    - extensions.gsd.checksum: SHA-256 of file content
    """
    content = source_path.read_text(encoding='utf-8')
    checksum = hashlib.sha256(content.encode('utf-8')).hexdigest()
    rel_path = str(source_path)  # relative to project root
    timestamp = datetime.now(timezone.utc).isoformat()

    return ContextNode(
        id=f"raw-gsd-{project_slug}-{source_path.stem}-{timestamp[:10]}",
        title=f"Raw Import: {source_path.name}",
        version=timestamp[:10],
        schema_version=CURRENT_SCHEMA_VERSION,
        type="context",
        status="done",
        source_tool="gsd",
        source_file=rel_path,
        imported_at=datetime.now(timezone.utc),
        derived_from=None,  # raw imports are roots
        content=content,
        extensions=Extensions(
            tool="gsd",
            data={
                "raw_import": True,
                "checksum": checksum,
                "original_path": rel_path,
            }
        ),
    )
```

**Design note:** Raw import nodes are ContextNodes (not a new type) because the `type` enum is fixed. The `extensions.gsd.raw_import: True` flag distinguishes them from regular context nodes. The `derived_from=None` is valid because raw imports have `source_tool="gsd"` -- wait, this conflicts with the `check_parsed_requires_derived_from` validator. Raw imports are the root of the derivation chain; they don't derive from anything.

**Important pitfall:** The IRNode base validator requires `derived_from` when `source_tool` is not `native`/`unknown`. Raw import nodes have `source_tool="gsd"` but no parent to derive from. Two options:
1. Use `source_tool="native"` for raw imports (they are natively created by the parser, not derived)
2. Set `derived_from` to self-reference (circular, semantically wrong)
3. Add a validator exception for raw imports

**Recommendation:** Use `source_tool="native"` for raw import nodes. They are created by ironspec itself, not derived from another IR document. The parser-generated IR nodes (PhaseNode, PlanNode, etc.) use `source_tool="gsd"` and `derived_from=<raw_import_id>`. This cleanly separates the provenance chain: raw import (native) -> IR node (gsd, derived_from raw import).

### Pattern 4: Emitter Output Structure (D-18, D-19)

```python
def emit_gsd(
    nodes: list[AnyIRNode],
    output_path: Path,
    overwrite: bool = False,
) -> EmitResult:
    """Emit IR nodes as a GSD .planning/ directory.

    Expects: SpecNode (project-level) + PhaseNodes + PlanNodes + TaskNodes
    + ContextNodes + ResearchNodes.

    Produces:
    output_path/
      .planning/
        ROADMAP.md        <- from SpecNode + PhaseNodes
        phases/
          <phase-slug>/
            <NN>-<NN>-PLAN.md   <- from PlanNode + TaskNodes
            <NN>-CONTEXT.md     <- from ContextNode
            <NN>-RESEARCH.md    <- from ResearchNode
            ...
    """
    ...
```

### Pattern 5: Round-Trip Test Harness (D-10)

```python
# src/ironspec/testing/round_trip.py
from dataclasses import dataclass

@dataclass
class FieldDiff:
    node_id: str
    field: str
    original: object
    round_tripped: object
    explained_by: str | None  # warning code that explains this diff, or None

@dataclass
class RoundTripReport:
    source_dir: str
    node_count_original: int
    node_count_round_tripped: int
    diffs: list[FieldDiff]
    unexplained_diffs: list[FieldDiff]  # diffs where explained_by is None
    passed: bool  # True if unexplained_diffs is empty

def round_trip_test(
    parse_fn,   # Callable[[Path], list[AnyIRNode]]
    emit_fn,    # Callable[[list[AnyIRNode], Path], EmitResult]
    source_dir: Path,
    work_dir: Path | None = None,
) -> RoundTripReport:
    """Run a full round-trip test: parse -> emit -> re-parse -> diff.

    1. parse_fn(source_dir) -> original nodes
    2. emit_fn(original nodes, work_dir) -> emitted files
    3. parse_fn(work_dir) -> round-tripped nodes
    4. Diff original vs round-tripped field-by-field
    5. Check every diff is explained by a parse_warning or emit_warning
    """
    ...
```

### Anti-Patterns to Avoid

- **Monolithic parser function:** Don't put all parsing logic in one function. The ROADMAP parser, phase directory walker, PLAN.md parser, and XML task extractor are distinct concerns with different failure modes. Separate them.

- **Regex for XML:** Don't use regex to parse individual XML element contents. Use `xml.etree.ElementTree` for the `<task>` block internals. Regex is only for extracting the `<task>...</task>` block boundaries from the surrounding markdown.

- **Byte-exact round-trip expectations:** The round-trip test compares IR node trees, not file contents. Markdown formatting may differ (extra blank lines, heading style) without being a failure. D-08 specifies semantic equivalence.

- **Fabricating missing data:** If ROADMAP.md has no explicit acceptance criteria, don't invent them. Create the PhaseNode with empty `acceptance_criteria` and attach a `gsd.no_acceptance_block` parse_warning. D-20 requires partial extraction, not data fabrication.

- **Mutating input nodes in emitter:** Per D-05/EMIT-05, the emitter must be read-only against input IR nodes. Deep-copy if you need to transform data for emission. The EmitResult carries warnings separately.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| XML parsing | Custom regex for XML element contents | `xml.etree.ElementTree` (stdlib) | Handles attributes, nested elements, text content; regex will break on edge cases |
| YAML frontmatter I/O | Custom YAML reader/writer | `ironspec.io.frontmatter.read_frontmatter/write_frontmatter` | Already exists with round-trip preservation |
| SHA-256 checksums | Custom hash function | `hashlib.sha256()` | Stdlib, standard, fast |
| Pydantic model construction | Manual dict-to-model mapping | `NodeType(**data)` constructor | Pydantic handles validation, type coercion, defaults |
| File content hashing | Read-then-hash pattern | Single `hashlib.sha256(path.read_bytes()).hexdigest()` | Bytes avoid encoding issues |

**Key insight:** The XML-in-markdown problem looks deceptively simple but has edge cases (code blocks containing XML, malformed task blocks, nested XML elements like `<verify><automated>...</automated></verify>`). Using stdlib ET for parsing after regex extraction handles all these correctly.

## Common Pitfalls

### Pitfall 1: Code Block False Positives in XML Extraction

**What goes wrong:** PLAN.md files contain code examples inside ``````` blocks. Some code examples include XML-like tags (`<task>`, `<context>`, etc.) as part of documentation or string literals. Naive regex matches these as real task blocks.

**Why it happens:** The PLAN.md format mixes markdown prose with XML `<task>` blocks. Code blocks can contain anything, including XML that looks identical to the real task structure.

**How to avoid:** Always strip fenced code blocks (````...`````) before running the XML extraction regex. Verified pattern:
```python
code_block_re = re.compile(r'```.*?```', re.DOTALL)
stripped = code_block_re.sub('', plan_body)
```

**Warning signs:** Task count doesn't match expected count; task text contains Python/bash code.

### Pitfall 2: Raw Import derived_from Validator Conflict

**What goes wrong:** Creating a raw import ContextNode with `source_tool="gsd"` triggers the `check_parsed_requires_derived_from` validator because `derived_from` is None.

**Why it happens:** Raw imports are roots of the derivation chain -- they don't derive from anything. But the validator assumes all non-native/non-unknown source_tool documents must have a derived_from.

**How to avoid:** Use `source_tool="native"` for raw import nodes (they are created by ironspec itself). Parser-generated IR nodes use `source_tool="gsd"` with `derived_from=<raw_import_id>`.

**Warning signs:** Pydantic ValidationError on raw import node construction.

### Pitfall 3: ROADMAP.md Structural Variation Across Projects

**What goes wrong:** Parser assumes a specific ROADMAP.md heading structure (e.g., `### Phase N: Title`) but different GSD projects use slightly different conventions. Some use `- [x] **Phase 1: Title**` list items, others use heading levels, some have decimal phases (03.1, 03.2).

**Why it happens:** GSD is a convention, not a strict format. ROADMAP.md is hand-written markdown with project-specific variations.

**How to avoid:** Parse multiple patterns:
1. `### Phase N: Title` -- heading style
2. `- [x] **Phase N: Title**` -- list item style (this project uses this)
3. Decimal phases: `Phase 03.1: Title` -- treat 03.1 as a valid phase number
4. Status markers: `[x]` = done, `[ ]` = not done, plus emoji variants

**Warning signs:** Phase count from ROADMAP doesn't match phase directory count.

### Pitfall 4: PLAN.md Frontmatter Type Coercion

**What goes wrong:** PLAN.md frontmatter has fields like `plan: 01` which YAML parses as integer 1, or `plan: "01"` which preserves as string. Also `depends_on: []` vs `depends_on:` (None vs empty list).

**Why it happens:** YAML type inference is implicit. Different GSD projects may quote or not quote values inconsistently.

**How to avoid:** Normalize all PLAN.md frontmatter values after reading:
- `plan` field: always convert to string (preserve leading zeros)
- `depends_on`: default to `[]` if None
- `wave`: convert to int
- `autonomous`: convert to bool

**Warning signs:** KeyError or TypeError when accessing frontmatter fields.

### Pitfall 5: Emitter Produces Files That Don't Round-Trip to Identical Nodes

**What goes wrong:** The emitter writes valid PLAN.md files, but when re-parsed, the resulting IR nodes differ from the originals in ways not explained by warnings. Common causes: field ordering differences, whitespace normalization, missing extension data.

**Why it happens:** The emitter and parser are developed independently. The emitter may not reproduce exactly the structure the parser expects.

**How to avoid:** Develop emitter and parser in tandem. For each emitter output format decision, verify the parser can extract the same data back. The round-trip test harness (D-10) is the primary verification tool -- run it continuously during development, not just at the end.

**Warning signs:** Round-trip test failures with unexplained diffs.

### Pitfall 6: Node ID Collisions Across Projects

**What goes wrong:** Two different GSD projects generate nodes with the same ID pattern (e.g., `phase-01-ir-schema`). When both are in the same vault (Phase 5), IDs collide.

**Why it happens:** ID generation from phase directory names is deterministic. Different projects can have similarly-named phases.

**How to avoid:** Include a project slug in all generated IDs: `gsd-<project-slug>-phase-01-ir-schema`. The project slug should be derived from the ROADMAP.md title or the directory name.

**Warning signs:** Duplicate node IDs in the output list.

## Code Examples

### ROADMAP.md Phase Entry Extraction

```python
import re

def extract_phases_from_roadmap(roadmap_text: str) -> list[dict]:
    """Extract phase entries from ROADMAP.md.

    Handles two common formats:
    1. List items: - [x] **Phase N: Title** - Description
    2. Heading + detail blocks under ## Phase Details / ### Phase N: Title
    """
    phases = []

    # Pattern 1: Phase list items (used by this project and CDK project)
    list_pattern = re.compile(
        r'-\s*\[([x ])\]\s*\*\*Phase\s+([\d.]+):\s*(.+?)\*\*'
        r'\s*-?\s*(.*?)(?=\n-\s*\[|\n\n|\n##|\Z)',
        re.DOTALL
    )

    for match in list_pattern.finditer(roadmap_text):
        done = match.group(1) == 'x'
        phase_num = match.group(2)
        title = match.group(3).strip()
        description = match.group(4).strip()
        phases.append({
            'number': phase_num,
            'title': title,
            'status': 'done' if done else 'draft',
            'description': description,
        })

    # Pattern 2: Phase detail blocks under ### Phase N: Title
    detail_pattern = re.compile(
        r'###\s*Phase\s+([\d.]+):\s*(.+?)\n'
        r'(.*?)(?=\n###\s*Phase|\n##[^#]|\Z)',
        re.DOTALL
    )

    for match in detail_pattern.finditer(roadmap_text):
        phase_num = match.group(1)
        title = match.group(2).strip()
        body = match.group(3).strip()

        # Extract structured fields from body
        goal = _extract_field(body, 'Goal')
        depends = _extract_field(body, 'Depends on')
        requirements = _extract_field(body, 'Requirements')
        success_criteria = _extract_success_criteria(body)
        plans_info = _extract_field(body, 'Plans')

        # Find or update existing phase entry
        existing = next((p for p in phases if p['number'] == phase_num), None)
        if existing:
            existing.update({
                'goal': goal,
                'depends_on': depends,
                'requirements': requirements,
                'success_criteria': success_criteria,
                'plans': plans_info,
                'detail_body': body,
            })
        else:
            phases.append({
                'number': phase_num,
                'title': title,
                'goal': goal,
                'depends_on': depends,
                'requirements': requirements,
                'success_criteria': success_criteria,
                'plans': plans_info,
                'detail_body': body,
            })

    return phases

def _extract_field(body: str, field_name: str) -> str | None:
    """Extract a **Field**: value line from a phase detail block."""
    pattern = re.compile(
        rf'\*\*{field_name}\*\*\s*:?\s*(.*?)(?=\n\*\*|\n>|\Z)',
        re.DOTALL
    )
    match = pattern.search(body)
    return match.group(1).strip() if match else None

def _extract_success_criteria(body: str) -> list[str]:
    """Extract numbered success criteria from a phase detail block."""
    pattern = re.compile(
        r'\*\*Success Criteria\*\*.*?\n((?:\s+\d+\..+\n?)+)',
        re.DOTALL
    )
    match = pattern.search(body)
    if not match:
        return []
    lines = match.group(1).strip().split('\n')
    return [re.sub(r'^\s*\d+\.\s*', '', line).strip() for line in lines if line.strip()]
```

### PLAN.md Frontmatter to Extensions Mapping (D-06)

```python
def plan_frontmatter_to_extensions(fm: dict) -> Extensions:
    """Map GSD PLAN.md frontmatter fields to extensions.gsd.

    GSD-specific fields: wave, depends_on (plan-level), autonomous,
    files_modified, requirements, must_haves.
    """
    gsd_data = {}

    for key in ('wave', 'depends_on', 'autonomous', 'files_modified',
                'requirements', 'must_haves', 'type'):
        if key in fm and fm[key] is not None:
            gsd_data[key] = fm[key]

    return Extensions(tool="gsd", data=gsd_data)
```

### Round-Trip Node Comparison

```python
def compare_nodes(
    original: list[AnyIRNode],
    round_tripped: list[AnyIRNode],
) -> list[FieldDiff]:
    """Compare two sets of IR nodes field-by-field.

    Matches nodes by ID. Reports diffs on every non-metadata field.
    Metadata fields excluded from comparison: imported_at, emit_targets.
    """
    diffs = []
    orig_by_id = {n.id: n for n in original}
    rt_by_id = {n.id: n for n in round_tripped}

    # Check for missing/extra nodes
    for nid in orig_by_id:
        if nid not in rt_by_id:
            diffs.append(FieldDiff(
                node_id=nid, field='(node)',
                original='exists', round_tripped='missing',
                explained_by=None,
            ))

    for nid in rt_by_id:
        if nid not in orig_by_id:
            diffs.append(FieldDiff(
                node_id=nid, field='(node)',
                original='missing', round_tripped='exists',
                explained_by=None,
            ))

    # Compare shared nodes field-by-field
    SKIP_FIELDS = {'imported_at', 'emit_targets', 'last_validated'}
    for nid in orig_by_id:
        if nid not in rt_by_id:
            continue
        orig = orig_by_id[nid]
        rt = rt_by_id[nid]
        for field_name in orig.model_fields:
            if field_name in SKIP_FIELDS:
                continue
            orig_val = getattr(orig, field_name)
            rt_val = getattr(rt, field_name)
            if orig_val != rt_val:
                # Check if a warning explains this diff
                explanation = _find_explaining_warning(orig, rt, field_name)
                diffs.append(FieldDiff(
                    node_id=nid, field=field_name,
                    original=orig_val, round_tripped=rt_val,
                    explained_by=explanation,
                ))

    return diffs
```

## GSD File Structure Reference

### Observed PLAN.md XML Tag Vocabulary

From analysis of all PLAN.md files across this project's phases 1-2:

| Tag | Occurrences | Content Type | Maps To |
|-----|------------|--------------|---------|
| `<tasks>` | 6 | Container for task blocks | (structural, not a node) |
| `<task>` | 10 | Task definition with attributes | TaskNode |
| `<name>` | 10 | Task title string | TaskNode.title |
| `<files>` | 10 | Comma-separated file paths | TaskNode extensions |
| `<action>` | 10 | Implementation instructions (markdown) | TaskNode.description |
| `<behavior>` | 5 | TDD test specifications | TaskNode.acceptance_criteria |
| `<verify>` | 10 | Verification container | TaskNode extensions |
| `<automated>` | 9 | Automated verification command | TaskNode extensions |
| `<acceptance_criteria>` | 9 | Per-task acceptance criteria list | TaskNode.acceptance_criteria |
| `<done>` | 10 | Completion summary | TaskNode extensions |
| `<read_first>` | 9 | Files to read before execution | TaskNode extensions |
| `<objective>` | 6 | Plan-level objective | PlanNode.goal |
| `<context>` | 6 | Plan-level context references | PlanNode.context |
| `<execution_context>` | 6 | Workflow reference paths | PlanNode extensions |
| `<verification>` | 6 | Plan-level verification commands | PlanNode extensions |
| `<success_criteria>` | 6 | Plan-level success criteria | PlanNode extensions |
| `<output>` | 6 | Post-completion output instructions | PlanNode extensions |
| `<interfaces>` | 4 | Interface contracts between plans | PlanNode.context |

### Task Block Attribute Vocabulary

| Attribute | Values | Maps To |
|-----------|--------|---------|
| `type` | "auto" | extensions.gsd.task_type |
| `tdd` | "true" / "false" | extensions.gsd.tdd |

### PLAN.md Frontmatter Fields

Standard fields observed across all 6 PLAN.md files in this project:

| Field | Type | Example | Maps To |
|-------|------|---------|---------|
| `phase` | string | "02-core-infrastructure" | (used for directory context) |
| `plan` | string/int | "01" or 01 | PlanNode ID component |
| `type` | string | "execute" | extensions.gsd.plan_type |
| `wave` | int | 1 | extensions.gsd.wave |
| `depends_on` | list | [] | PlanNode.depends_on |
| `files_modified` | list | ["src/ironspec/models/base.py"] | extensions.gsd.files_modified |
| `autonomous` | bool | true | extensions.gsd.autonomous |
| `requirements` | list | ["SCHM-02", "INFR-01"] | extensions.gsd.requirements |
| `must_haves` | dict | {truths: [...], artifacts: [...]} | extensions.gsd.must_haves |

## Gate 2 Test Spec Sources

### Available GSD Specs (D-13)

Per D-13, need 5 real GSD specs with structural variety. Verified available sources:

| # | Source | Location | Phases | Variety |
|---|--------|----------|--------|---------|
| 1 | IronSpec (this project) | `.planning/` | 7 phases (2 complete with full artifacts) | Rich: CONTEXT, RESEARCH, VALIDATION, VERIFICATION, DISCUSSION-LOG, SUMMARY |
| 2 | CDK Platform Refactor (CORE-9970) | `~/dev/cfenogli0/vaults/work/repos/cdk-self-hosted-python/CORE-9970-reliability-and-delete-audit/.planning/` | 7+ phases including decimal (03.1, 03.2, 03.3) | Decimal phases, many plans per phase (up to 7), work project |
| 3 | CDK Auto-Join Config (CORE-9920) | `~/dev/cfenogli0/vaults/work/repos/cdk-self-hosted-python/CORE-9920-auto-join-config-refac/milestone-v1.0/` | Same structure as CORE-9970 (appears to be related milestone) | Milestone subdirectory structure |
| 4 | Acme-Platform | `~/dev/cfenogli0/acme-platform/.planning/` | Has MILESTONES.md but no phases/ dir (different GSD version) | Edge case: milestone-based structure without phases |
| 5 | (Need 5th source) | TBD -- may need to use a synthetic GSD spec or find an open-source repo | -- | Needed for variety |

**Structural variety covered:**
- Integer phases (IronSpec: 1-7)
- Decimal/inserted phases (CDK: 03.1, 03.2, 03.3)
- Varying plan counts (IronSpec: 3 plans/phase; CDK: up to 7)
- Varying auxiliary file presence (some phases have all artifacts, some have minimal)
- Milestone subdirectory structure (CORE-9920)

**Note on acme-platform:** The acme-platform `.planning/` has MILESTONES.md instead of ROADMAP.md and no `phases/` directory. This is a different GSD version or convention. The auto-detection (D-21) would return low confidence for this structure. It makes a good edge case test for the detector but is NOT a valid Gate 2 round-trip spec.

**Recommendation for 5th spec:** Create a minimal synthetic GSD spec with the standard structure (ROADMAP.md + phases/ + at least one PLAN.md). This tests the parser's handling of a stripped-down project. Alternatively, search for open-source GSD repos on GitHub.

## State of the Art

| Old Approach (Phase 1) | Current Approach (Phase 3) | When Changed | Impact |
|-------------------------|---------------------------|--------------|--------|
| One IR node per phase | Hierarchical: SpecNode -> PhaseNode -> PlanNode -> TaskNode | Phase 2 decision after 93% loss finding | Preserves plan/task granularity; near-lossless for structured fields |
| `IRDocument` dataclass | Pydantic models with discriminated union | Phase 2 implementation | Type-safe construction, automatic validation, JSON Schema export |
| `python-frontmatter` + `pyyaml` | `ruamel.yaml` with round-trip mode | Phase 2 implementation | Preserves YAML key order, quoting, comments |
| Single raw import per project | One raw import per source file (D-11) | Phase 3 CONTEXT decision | Per-file drift detection, finer-grained provenance |

**Deprecated/outdated from `docs/parser-gsd.md`:**
- `parse_gsd(project_root, granularity, vault_path)` signature -- replaced by D-15 two-level API
- `IRDocument` type name -- now `AnyIRNode` (Pydantic discriminated union)
- `python-frontmatter` dependency -- replaced by `ruamel.yaml` via `ironspec.io.frontmatter`
- `pyyaml` dependency -- replaced by `ruamel.yaml`
- Phase-level and slice-level granularity toggle -- replaced by hierarchical parsing (always full depth)
- Warning taxonomy from docs/parser-gsd.md -- needs extension for hierarchical node types (plan-level, task-level, context-level warnings)

## Open Questions

1. **Raw import node type and derived_from**
   - What we know: Raw imports are roots of the derivation chain, storing verbatim source content with checksums.
   - What's unclear: Should raw imports be ContextNodes with `source_tool="native"`, or should the `check_parsed_requires_derived_from` validator be updated to exempt raw imports?
   - Recommendation: Use `source_tool="native"` for raw imports. This is semantically correct (ironspec creates them, not a foreign tool) and requires no model changes. The `extensions.gsd.raw_import=True` flag distinguishes them.

2. **ID generation scheme**
   - What we know: IDs must be stable, unique, human-readable (per ir-schema.md). Need to include project slug to avoid cross-project collisions.
   - What's unclear: Exact format. Options: `gsd-ironspec-phase-01`, `gsd-ironspec-01-ir-schema`, or hash-based.
   - Recommendation: `gsd-<project_slug>-<type>-<phase_num>[-<plan_num>[-<task_num>]]`. Example: `gsd-ironspec-phase-01`, `gsd-ironspec-plan-01-01`, `gsd-ironspec-task-01-01-01`. Deterministic, human-readable, collision-resistant with project slug.

3. **Warning taxonomy extension**
   - What we know: `docs/parser-gsd.md` defines 8 warning codes at the phase level. D-20 requires partial extraction with warnings for all node types.
   - What's unclear: Full set of new warning codes needed for plan-level, task-level, and context-level parsing.
   - Recommendation: Extend the taxonomy during implementation. Start with the existing 8, add `gsd.plan_*`, `gsd.task_*`, `gsd.context_*` prefixed warnings as needed. Document the complete final taxonomy in the research summary.

4. **Registry/index file location and format (D-17)**
   - What we know: Need a JSON file mapping source paths to raw import node IDs and checksums. Faster than directory scanning for supersedes detection.
   - What's unclear: Where to store it. Options: `.planning/.ironspec-registry.json`, `<output_dir>/.registry.json`, or a parameter to the parse function.
   - Recommendation: Store at `<project_root>/.planning/.ironspec-registry.json`. It belongs with the GSD project, is naturally gitignored, and the parser knows where to find it.

5. **Emitter handling of ContextNode subtypes**
   - What we know: ContextNodes represent CONTEXT.md, DISCUSSION-LOG.md, SUMMARY.md, VERIFICATION.md, and VALIDATION.md. The emitter needs to reconstruct the correct filename.
   - What's unclear: How to distinguish which ContextNode maps to which filename.
   - Recommendation: Use `extensions.gsd.source_type` field on ContextNodes during parsing. Values: "context", "discussion_log", "summary", "verification", "validation". The emitter reads this to reconstruct filenames.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 8.0+ (installed) |
| Config file | pyproject.toml `[tool.pytest.ini_options]` |
| Quick run command | `pytest tests/test_parsers_gsd.py -x -q` |
| Full suite command | `pytest tests/ -x -q` |

### Phase Requirements -> Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| PARS-01 | Parser extracts PhaseNode per phase from ROADMAP.md + phase dirs | integration | `pytest tests/test_parsers_gsd.py::test_parse_project_creates_phase_nodes -x` | Wave 0 |
| PARS-03 | Auto-detection of GSD project structure | unit | `pytest tests/test_parsers_gsd.py::test_detect_gsd -x` | Wave 0 |
| PARS-04 | Raw import created per file with SHA-256 | unit | `pytest tests/test_parsers_gsd.py::test_raw_import_creation -x` | Wave 0 |
| PARS-05 | Unmapped fields produce parse_warnings | unit | `pytest tests/test_parsers_gsd.py::test_unmapped_fields_produce_warnings -x` | Wave 0 |
| PARS-06 | Auto-detection returns confidence score | unit | `pytest tests/test_parsers_gsd.py::test_detect_gsd_confidence -x` | Wave 0 |
| PARS-07 | Drift detection via checksum comparison | unit | `pytest tests/test_parsers_gsd.py::test_drift_detection -x` | Wave 0 |
| PARS-08 | GSD parser does not fabricate ConstitutionNode | unit | `pytest tests/test_parsers_gsd.py::test_no_constitution_fabrication -x` | Wave 0 |
| PARS-09 | Re-parse creates supersedes chain | integration | `pytest tests/test_parsers_gsd.py::test_supersedes_chain -x` | Wave 0 |
| EMIT-01 | Emitter produces valid PLAN.md structure | integration | `pytest tests/test_emitters_gsd.py::test_emit_plan_md -x` | Wave 0 |
| EMIT-03 | Emitter generates emit_warnings for unexpressible fields | unit | `pytest tests/test_emitters_gsd.py::test_emit_warnings -x` | Wave 0 |
| EMIT-04 | Emitted files have provenance footer | unit | `pytest tests/test_emitters_gsd.py::test_provenance_footer -x` | Wave 0 |
| EMIT-05 | Emitter does not modify input nodes | unit | `pytest tests/test_emitters_gsd.py::test_emitter_read_only -x` | Wave 0 |
| EMIT-06 | Provenance marker in emitted output | unit | `pytest tests/test_emitters_gsd.py::test_provenance_footer -x` | Wave 0 (same as EMIT-04) |
| TRIP-01 | GSD round-trip is lossless for all parsed fields | integration | `pytest tests/test_round_trip.py::test_gsd_round_trip_lossless -x` | Wave 0 |
| TRIP-03 | 5 real specs pass Gate 2 | integration | `pytest tests/test_round_trip.py::test_gate2_real_specs -x` | Wave 0 |
| TRIP-05 | Every diff explained by warning | integration | `pytest tests/test_round_trip.py::test_unexplained_diffs -x` | Wave 0 |

### Sampling Rate

- **Per task commit:** `pytest tests/test_parsers_gsd.py tests/test_emitters_gsd.py -x -q`
- **Per wave merge:** `pytest tests/ -x -q`
- **Phase gate:** Full suite green + Gate 2 round-trip on 5 real specs

### Wave 0 Gaps

- [ ] `tests/test_parsers_gsd.py` -- covers PARS-01, PARS-03, PARS-04, PARS-05, PARS-06, PARS-07, PARS-08, PARS-09
- [ ] `tests/test_emitters_gsd.py` -- covers EMIT-01, EMIT-03, EMIT-04, EMIT-05, EMIT-06
- [ ] `tests/test_round_trip.py` -- covers TRIP-01, TRIP-03, TRIP-05
- [ ] `tests/conftest.py` updates -- fixtures for GSD project structure (tmp_path with ROADMAP.md, phase dirs, PLAN.md files)
- [ ] `test-specs/gsd-projects/` -- 5 real GSD project snapshots for Gate 2 testing (or reference paths to existing projects)

## Sources

### Primary (HIGH confidence)
- Project source code: `src/ironspec/models/*.py` -- all 7 node types, field definitions, validators
- Project source code: `src/ironspec/io/frontmatter.py` -- existing YAML I/O with round-trip preservation
- Project source code: `src/ironspec/validate/schema.py` -- existing validation infrastructure
- Project docs: `docs/parser-gsd.md` -- GSD field mapping tables, warning taxonomy (needs updating for hierarchical model)
- Project docs: `docs/emitters.md` -- emitter contract, GSD field mapping (needs updating for hierarchical model)
- Project docs: `docs/ir-schema.md` -- canonical schema definition
- Project docs: `docs/validation-protocol.md` -- Gate 2 process and pass criteria
- Project artifacts: `test-specs/reports/gate1-log.md` -- 93% loss finding, extension frequency analysis
- Phase 3 CONTEXT.md: 21 locked decisions (D-01 through D-21)
- Phase 3 DISCUSSION-LOG.md: alternatives considered for each decision

### Secondary (MEDIUM confidence)
- Real GSD PLAN.md files: analyzed 6 files from this project + examined CDK project structure
- Python stdlib `xml.etree.ElementTree`: verified parsing of actual `<task>` blocks from this project's PLAN.md files
- Python stdlib `hashlib`: standard SHA-256, verified against actual file content

### Tertiary (LOW confidence)
- 5th Gate 2 test spec source: may need synthetic construction or open-source discovery
- Warning taxonomy completeness: will be finalized during implementation as edge cases emerge

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- all dependencies already installed, no new packages needed
- Architecture: HIGH -- node types exist, parser/emitter are new modules following established patterns
- Pitfalls: HIGH -- verified against actual project files and real GSD specs
- Round-trip testing: MEDIUM -- harness design is sound but Gate 2 execution may surface unexpected structural variations

**Research date:** 2026-04-02
**Valid until:** 2026-05-02 (stable -- project dependencies pinned, GSD format is convention-based)
