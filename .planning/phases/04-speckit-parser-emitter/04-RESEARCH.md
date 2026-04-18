# Phase 4: SpecKit Parser & Emitter - Research

**Researched:** 2026-04-18
**Domain:** SpecKit `.specify/` directory parsing, IR node generation, round-trip fidelity
**Confidence:** HIGH

## Summary

Phase 4 builds the SpecKit parser and emitter following the exact same structural patterns established by Phase 3's GSD parser/emitter. The codebase already has all infrastructure: Pydantic models for all 7 node types, the Registry class for raw imports and drift detection, the frontmatter I/O module, and the reusable round-trip test harness. The SpecKit parser walks a `.specify/` directory (4 markdown files) instead of a `.planning/` directory. The key novel element is ConstitutionNode creation from constitution.md with `governed_by` edges on PhaseNodes -- this is the first parser to exercise that IR relationship type.

The real GitHub SpecKit (github/spec-kit) uses `.speckit/` as its directory name after a restructuring from root-level directories. However, the IronSpec parser spec (`docs/parser-speckit.md`) consistently references `.specify/` as the target directory. The CONTEXT.md decisions (D-01 through D-16) also reference `.specify/`. The parser should detect both `.specify/` and `.speckit/` for robustness, but the primary target is `.specify/` per existing documentation.

No real `.specify/` directories exist on this machine. All 5 Gate 2 specs will need to be synthetic fixtures faithful to the SpecKit template format. The existing `test-specs/speckit/` directory contains 4 manually-translated IR documents (from Phase 1), not actual `.specify/` directory structures. These serve as field-mapping references but cannot be parsed by the new parser directly.

**Primary recommendation:** Mirror the GSD parser/emitter module structure exactly. Use `_specification.py`, `_constitution.py`, `_tasks.py`, `_plan.py` sub-modules under `parsers/speckit/` for individual file parsing, with `speckit.py` as the entry point. Reuse `_registry.py`, `create_raw_import`, `file_checksum`, and `round_trip_test` directly from Phase 3.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- D-01: constitution.md becomes a ConstitutionNode (not flattened to constraints[]). Each feature's PhaseNode gets a `governed_by` edge pointing at the ConstitutionNode.
- D-02: `constraints[]` on feature PhaseNodes comes from technical-plan.md only, not constitution.md.
- D-03: The existing parser spec (`docs/parser-speckit.md`) "Constitution Handling" section is OUTDATED. Follow D-01/D-02 instead.
- D-04: Each feature section in specification.md becomes a PhaseNode. PhaseNode.children references TaskNodes.
- D-05: A single SpecNode represents the overall `.specify/` project. SpecNode.children references PhaseNodes (features) and the ConstitutionNode. source_tool=speckit.
- D-06: Tasks from tasks.md become TaskNodes as children of their correlated PhaseNode (or SpecNode for orphans).
- D-07: Mix of real + synthetic: find 1-2 real SpecKit projects + supplement with 3-4 synthetic fixtures. Total: 5 specs for Gate 2.
- D-08: Synthetic fixtures should cover edge cases: missing optional files, multi-feature specs, numbered vs unnumbered principles, different task formats, varying completion states.
- D-09: Strict match + orphan pool for task correlation. Tasks with explicit feature references attach to PhaseNode. Unmatched tasks become children of SpecNode with a parse_warning. No fuzzy matching.
- D-10: Parse_warning code for orphan tasks: `speckit.task_unmatched` (severity: info).
- D-11: Two-level API: `parse_speckit_project(root: Path) -> list[AnyIRNode]` for full project, plus a single-feature parse function.
- D-12: Round-trip test harness from `ironspec.testing.round_trip` reused directly.
- D-13: Provenance footer only (EMIT-04 attribution). Footer includes source_tool, IR node ID, schema_version.
- D-14: Semantic equivalence for round-trip diffs, not byte-exact file reproduction.
- D-15: Partial extraction on malformed files. Extract what's parseable, attach parse_warnings.
- D-16: One raw import node per `.specify/` project (not per file), with individual checksums per file.

### Claude's Discretion
- Internal module layout for SpecKit parser/emitter
- Feature boundary detection regex/parsing approach within specification.md
- How to extract technical-plan.md constraints (keyword heuristic details)
- Status inference thresholds from tasks.md completion ratios
- Whether to update `docs/parser-speckit.md` to reflect ConstitutionNode decisions

### Deferred Ideas (OUT OF SCOPE)
None -- discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| PARS-02 | SpecKit parser extracts one IR node per feature from .specify/ structure | Feature boundary detection in specification.md (h2 pattern), PhaseNode per feature per D-04, ConstitutionNode from constitution.md per D-01 |
| EMIT-02 | SpecKit emitter produces valid .specify/ structure from IR node | Four-file emission (specification.md, constitution.md, technical-plan.md, tasks.md) with provenance footer per D-13 |
| TRIP-02 | SpecKit -> IR -> SpecKit round-trip is lossless | Round-trip harness reuse per D-12, semantic equivalence per D-14, 5 specs per D-07 |
| TRIP-04 | 5 real SpecKit specs pass Gate 2 round-trip diff checklist | Synthetic fixtures per D-07/D-08, Gate 2 diff checklist from validation-protocol.md |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Parse .specify/ directory | Parser module | I/O (frontmatter) | Parser owns file discovery, section extraction; I/O handles YAML frontmatter |
| Create ConstitutionNode | Parser module | Models | Parser creates instances; model provides validators and type |
| Feature boundary detection | Parser module | -- | Pure regex/heading analysis of specification.md |
| Task-to-feature correlation | Parser module | -- | Pattern matching on task prefixes per D-09 |
| Emit .specify/ directory | Emitter module | I/O (frontmatter) | Emitter generates markdown structure; I/O writes frontmatter files |
| Round-trip testing | Testing harness | Parser + Emitter | Harness orchestrates; parser/emitter are callables passed in |
| Raw import + drift detection | Registry module | Parser | Registry provides checksum/tracking; parser creates raw imports |

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pydantic | >=2.10 | IR node models, validation | Already in project deps, enforces schema [VERIFIED: pyproject.toml] |
| ruamel.yaml | >=0.18 | Frontmatter read/write | Already in project deps, round-trip YAML preservation [VERIFIED: pyproject.toml] |
| click | >=8.1 | CLI framework | Already in project deps [VERIFIED: pyproject.toml] |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| re (stdlib) | -- | Feature boundary detection, heading parsing | All markdown section extraction |
| hashlib (stdlib) | -- | SHA-256 checksums for raw imports | Drift detection per D-16 |
| pathlib (stdlib) | -- | Directory traversal of .specify/ | File discovery |
| copy (stdlib) | -- | Deep copy for EMIT-05 read-only guarantee | Emitter entry point |

### Alternatives Considered
None relevant. Phase 4 uses the exact same stack as Phase 3. No new dependencies needed.

**Installation:** No new packages required. Existing `pip install -e .` covers everything.

## Architecture Patterns

### System Architecture Diagram

```
.specify/ directory
    |
    +-- constitution.md ----> parse_constitution() ----> ConstitutionNode
    |                                                        |
    +-- specification.md ---> parse_specification() ---> PhaseNode[] (one per feature)
    |                              |                         |
    |                              |                    governed_by -> ConstitutionNode.id
    |                              |
    +-- technical-plan.md --> parse_technical_plan() --> constraints[] on PhaseNodes
    |
    +-- tasks.md ----------> parse_tasks() -----------> TaskNode[]
                                  |                         |
                                  +-- correlate ---------> PhaseNode.children (matched)
                                  |                    or SpecNode.children (orphans)
                                  |
                             create_raw_import() -------> ContextNode (raw import, one per project)
                                  |
                             SpecNode (project-level) <-- children: PhaseNode IDs + ConstitutionNode ID
```

Round-trip flow:
```
.specify/ --[parse]--> [SpecNode, ConstitutionNode, PhaseNode[], TaskNode[], raw_import]
                                      |
                                      v
                              [emit_speckit()]
                                      |
                                      v
                              .specify/ (reconstructed)
                                      |
                                      v
                              [parse_speckit_project()]
                                      |
                                      v
                              compare_nodes() -> RoundTripReport
```

### Recommended Project Structure
```
src/ironspec/
  parsers/
    __init__.py              # Updated: add parse_speckit_project, detect_speckit
    speckit.py               # Entry point: parse_speckit_project(), detect_speckit()
    _specification.py        # specification.md feature extraction
    _constitution.py         # constitution.md -> ConstitutionNode
    _tasks.py                # tasks.md -> TaskNode[] with correlation
    _technical_plan.py       # technical-plan.md -> constraints[]
    _registry.py             # REUSE: existing, unchanged
    gsd.py                   # EXISTING: unchanged
    _plan.py                 # EXISTING: unchanged
    _roadmap.py              # EXISTING: unchanged
  emitters/
    __init__.py              # Updated: add emit_speckit
    speckit.py               # Entry point: emit_speckit()
    _specification.py        # SpecNode + PhaseNodes -> specification.md
    _constitution.py         # ConstitutionNode -> constitution.md
    _tasks.py                # TaskNodes -> tasks.md
    _technical_plan.py       # constraints -> technical-plan.md
    gsd.py                   # EXISTING: unchanged
    _plan.py                 # EXISTING: unchanged
    _roadmap.py              # EXISTING: unchanged
tests/
  test_speckit_parser.py     # Parser unit tests
  test_speckit_emitter.py    # Emitter unit tests
  test_speckit_roundtrip.py  # Round-trip + Gate 2 tests
  conftest.py                # Updated: add speckit fixture builders
```

### Pattern 1: Parser Entry Point (mirrors GSD pattern)
**What:** Single public function that walks directory, creates all nodes, returns flat list
**When to use:** Always -- this is the mandated API pattern (D-11)
**Example:**
```python
# Source: GSD parser (src/ironspec/parsers/gsd.py) -- adapted for SpecKit
def parse_speckit_project(
    root: Path,
    registry_path: Path | None = None,
) -> list:
    """Parse a full .specify/ directory into an IR node tree.

    Returns flat list of all nodes: SpecNode, ConstitutionNode, PhaseNodes,
    TaskNodes, and raw import ContextNode.
    """
    specify_dir = root / ".specify"
    if not specify_dir.is_dir():
        # Also check .speckit/ for compatibility
        specify_dir = root / ".speckit"
        if not specify_dir.is_dir():
            return []

    spec_md = specify_dir / "specification.md"
    if not spec_md.is_file():
        return []  # Detection requires specification.md per parser spec

    # ... create raw import (ONE per project, D-16)
    # ... parse each file
    # ... correlate tasks to features
    # ... build SpecNode with children
    return nodes
```

### Pattern 2: Feature Boundary Detection in specification.md
**What:** Extract one PhaseNode per feature from h2-level headings
**When to use:** Parsing specification.md
**Example:**
```python
# Source: SpecKit parser spec (docs/parser-speckit.md) + D-04
import re

# Detect "## Feature N: Title" or "## N. Title" patterns
_FEATURE_RE = re.compile(
    r"^##\s+(?:Feature\s+)?(\d+)[.:]\s*(.+)$",
    re.MULTILINE
)

def extract_features(body: str) -> list[dict]:
    """Extract feature sections from specification.md body.

    Each feature becomes a PhaseNode (D-04).
    Returns list of dicts with: number, title, body (section content).
    """
    matches = list(_FEATURE_RE.finditer(body))
    features = []
    for i, m in enumerate(matches):
        start = m.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(body)
        features.append({
            "number": m.group(1),
            "title": m.group(2).strip(),
            "body": body[start:end].strip(),
        })
    return features
```

### Pattern 3: Raw Import with Multi-File Checksums (D-16)
**What:** One raw import ContextNode for the entire .specify/ project
**When to use:** Every parse invocation
**Example:**
```python
# Source: parser spec raw import format + D-16
from ironspec.parsers._registry import file_checksum

def create_speckit_raw_import(
    specify_dir: Path, project_slug: str
) -> ContextNode:
    """One raw import per project. Each source file gets its own checksum."""
    checksums = {}
    source_files = []
    for fname in ["constitution.md", "specification.md",
                  "technical-plan.md", "tasks.md"]:
        fpath = specify_dir / fname
        if fpath.is_file():
            checksums[fname] = file_checksum(fpath)
            source_files.append(str(fpath))

    return ContextNode(
        id=f"raw-speckit-{project_slug}-{timestamp[:10]}",
        # ...
        extensions={
            "tool": "speckit",
            "data": {
                "raw_import": True,
                "checksums": checksums,
                "source_files": source_files,
            },
        },
    )
```

### Pattern 4: ConstitutionNode Creation (D-01)
**What:** Parse constitution.md into a ConstitutionNode with principles[]
**When to use:** When constitution.md exists
**Example:**
```python
# Source: ConstitutionNode model (src/ironspec/models/constitution.py) + D-01
def parse_constitution(
    constitution_path: Path, project_slug: str, raw_import_id: str
) -> ConstitutionNode:
    """Parse constitution.md into a ConstitutionNode.

    Extracts numbered principles and section headings.
    """
    fm, body = read_frontmatter(constitution_path)
    principles = extract_principles(body)

    return ConstitutionNode(
        id=f"speckit-{project_slug}-constitution",
        title=fm.get("title", "Project Constitution"),
        type="constitution",
        source_tool="speckit",
        principles=principles,
        # ...
    )
```

### Pattern 5: Task Correlation (D-09)
**What:** Match tasks to features by explicit references, orphans to SpecNode
**When to use:** After parsing both specification.md and tasks.md
**Example:**
```python
# Source: D-09 strict match + orphan pool
_TASK_FEATURE_RE = re.compile(
    r"(?:Feature\s+|F)(\d+)[:\s]", re.IGNORECASE
)

def correlate_tasks(
    task_nodes: list[TaskNode],
    feature_numbers: dict[str, str],  # feature_num -> phase_node_id
) -> tuple[dict[str, list[str]], list[TaskNode]]:
    """Match tasks to features. Returns (matched, orphans).

    Strict matching only per D-09. No fuzzy/keyword matching.
    """
    matched: dict[str, list[str]] = {pid: [] for pid in feature_numbers.values()}
    orphans: list[TaskNode] = []

    for task in task_nodes:
        m = _TASK_FEATURE_RE.search(task.title)
        if m and m.group(1) in feature_numbers:
            phase_id = feature_numbers[m.group(1)]
            matched[phase_id].append(task.id)
        else:
            orphans.append(task)

    return matched, orphans
```

### Anti-Patterns to Avoid
- **Constitution flattening to constraints[]:** D-01/D-02/D-03 explicitly override the parser spec. Constitution maps to ConstitutionNode, NOT to constraints[] on PhaseNodes. The `speckit.constitution_flattened` warning from the parser spec is obsolete.
- **Per-file raw imports:** D-16 mandates ONE raw import per project, not one per file. Each file gets a checksum entry within the single raw import's extensions.data.
- **Fuzzy task matching:** D-09 prohibits keyword/fuzzy matching. Only explicit feature references ("Feature 1:", "F1:") trigger correlation. Everything else is an orphan.
- **Byte-exact round-trip comparison:** D-14 requires semantic equivalence. Use the existing round_trip_test harness which already implements SKIP_FIELDS and provenance stripping.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| YAML frontmatter parsing | Custom YAML parser | `ironspec.io.frontmatter.read_frontmatter()` | Already handles ruamel.yaml round-trip preservation |
| Raw import creation | Custom checksum/node creation | `ironspec.parsers._registry.create_raw_import()` (adapted) | Handles source_tool=native, timestamp IDs, checksum |
| Registry/drift detection | Custom file tracking | `ironspec.parsers._registry.Registry` | Load/save/prune/has_changed already built |
| Round-trip testing | Custom diff framework | `ironspec.testing.round_trip.round_trip_test()` | compare_nodes, SKIP_FIELDS, provenance stripping, warning explanation matching |
| Provenance footer | Custom footer generation | `ironspec.emitters.gsd.build_provenance_footer()` | Template-based, reusable across emitters |
| Deep copy for EMIT-05 | Manual field copying | `copy.deepcopy()` at emitter entry | Same pattern as GSD emitter |

**Key insight:** Phase 3 established all reusable infrastructure. Phase 4's novelty is in the domain-specific parsing logic (SpecKit markdown format) and ConstitutionNode creation, not in framework-level concerns.

## Common Pitfalls

### Pitfall 1: Parser Spec Contradicts CONTEXT.md on Constitution Handling
**What goes wrong:** Following the parser spec's "Constitution Handling" section leads to D-01/D-02/D-03 violations -- constitution principles flatten to constraints[] instead of creating a ConstitutionNode.
**Why it happens:** The parser spec was written before the Constitution decision was finalized. D-03 explicitly marks that section as OUTDATED.
**How to avoid:** Always check CONTEXT.md decisions first. The warning `speckit.constitution_flattened` from the parser spec is obsolete. Replace with ConstitutionNode-appropriate warnings.
**Warning signs:** Any code that populates `constraints[]` from constitution.md content.

### Pitfall 2: Raw Import Per File Instead of Per Project
**What goes wrong:** Creating 4 raw import ContextNodes (one per .specify/ file) instead of 1.
**Why it happens:** GSD creates raw imports per file. SpecKit has different semantics per D-16.
**How to avoid:** Create ONE raw import node for the entire .specify/ project. Store per-file checksums in `extensions.data.checksums`.
**Warning signs:** Multiple ContextNodes with `raw_import: True` for one .specify/ project.

### Pitfall 3: Feature Detection Regex Too Narrow or Too Broad
**What goes wrong:** Regex misses features with non-standard heading formats, or matches subsections as features.
**Why it happens:** SpecKit specification.md doesn't have a strict heading schema. Features may use "## Feature 1:", "## 1.", or even "## Authentication System" without numbers.
**How to avoid:** Start with the numbered pattern ("## Feature N:" or "## N."), then fall back to any h2 headings that look like feature boundaries. Generate `speckit.feature_boundary_heuristic` warning when using fallback.
**Warning signs:** Test fixture with 3 features producing 1 or 5 PhaseNodes.

### Pitfall 4: Emitter Generates Files Parser Can't Re-Parse
**What goes wrong:** Round-trip fails because emitted specification.md uses different heading format than parser expects.
**Why it happens:** Emitter and parser developed separately with implicit format assumptions.
**How to avoid:** Write emitter to use the exact heading format the parser detects: `## Feature {N}: {title}`. Test round-trip early (not as a final step).
**Warning signs:** Round-trip test produces node count mismatches.

### Pitfall 5: No Real .specify/ Directories Available
**What goes wrong:** Gate 2 requires 5 specs but no real SpecKit projects exist on this machine.
**Why it happens:** SpecKit adoption is new. The `.specify/` convention may exist only in the GitHub spec-kit repo and early adopters.
**How to avoid:** Per D-07, use all synthetic fixtures. Make them structurally faithful to the SpecKit template format documented in `docs/parser-speckit.md` and the real spec-kit templates (constitution-template.md, spec-template.md, plan-template.md, tasks-template.md).
**Warning signs:** Synthetic fixtures that don't exercise the full SpecKit format (missing optional files, single-feature only, no task correlation).

### Pitfall 6: Status Inference Edge Cases
**What goes wrong:** Status computed from tasks.md completion ratio produces unexpected values.
**Why it happens:** Edge cases: 0 tasks (draft), all tasks done (done), no tasks.md (draft), tasks.md with non-standard checkbox format.
**How to avoid:** Define clear thresholds: 0% = draft, >0% and <100% = in_progress, 100% = done. No tasks.md = draft. Generate `speckit.status_inferred` warning always.
**Warning signs:** Round-trip test produces status diffs.

## Code Examples

### Example 1: Specification.md Feature Section

Based on the real SpecKit spec-template.md format [CITED: github.com/github/spec-kit/blob/main/templates/spec-template.md]:

```markdown
# My Project Specification

## Feature 1: User Authentication

Users can authenticate with email and password.

### Background

The app needs secure user auth before accessing protected resources.

### Acceptance Criteria

- [ ] User can register with email and password
- [ ] User can login with valid credentials
- [ ] Invalid credentials return clear error message

### In Scope

- Registration endpoint
- Login endpoint
- JWT token issuance

### Out of Scope

- OAuth social login
- Multi-factor authentication

## Feature 2: Dashboard

Users see a summary dashboard after login.
...
```

### Example 2: Constitution.md Format

Based on the real SpecKit constitution-template.md [CITED: github.com/github/spec-kit/blob/main/templates/constitution-template.md]:

```markdown
# Project Constitution

## Core Principles

1. **Library-First**: Features must begin as standalone libraries before integration
2. **Test-First (NON-NEGOTIABLE)**: Tests written before implementation code
3. **No External Dependencies**: Without explicit justification and approval

## Constraints

- Python 3.11+
- No LLM calls in core package
- All I/O must be async-compatible
```

### Example 3: Tasks.md Format

Based on the real SpecKit tasks-template.md [CITED: github.com/github/spec-kit/blob/main/templates/tasks-template.md]:

```markdown
# Implementation Tasks

## Feature 1: User Authentication

- [x] [T-001] Set up auth module structure
- [x] [T-002] Implement password hashing
- [ ] [T-003] Create registration endpoint
- [ ] [T-004] Create login endpoint

## Feature 2: Dashboard

- [ ] [T-005] Create dashboard layout
- [ ] [T-006] Implement data fetching
```

### Example 4: Technical-Plan.md Format

Based on the real SpecKit plan-template.md [CITED: github.com/github/spec-kit/blob/main/templates/plan-template.md]:

```markdown
# Technical Plan

## Stack

- Language: Python 3.11
- Framework: FastAPI
- Database: PostgreSQL
- ORM: SQLAlchemy

## Architecture

### Constraints

- All endpoints must be authenticated
- Database migrations use Alembic
- Response time < 200ms for API calls

### Dependencies

- Feature 2 depends on Feature 1 (auth required for dashboard)
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Constitution flattened to constraints[] | ConstitutionNode with governed_by edges | Phase 1 -> Phase 2 (D-09 verdict) | Parser must create ConstitutionNode, not populate constraints from constitution |
| speckit.constitution_flattened warning | Obsolete per D-03 | Phase 4 CONTEXT | Warning taxonomy entry replaced |
| SpecKit root directory (.specify/) | .speckit/ in actual GitHub spec-kit | 2025 (PR #86) | Parser should detect both directory names |

**Deprecated/outdated:**
- `docs/parser-speckit.md` "Constitution Handling" section: D-03 marks it outdated. Do NOT flatten constitution to constraints.
- `speckit.constitution_flattened` warning code: No longer applicable. Replace with `speckit.constitution_missing` (when no constitution.md) or ConstitutionNode-specific warnings.

## Warning Taxonomy Update

The parser spec defines 9 warnings. Per D-01/D-02/D-03, the taxonomy needs revision:

| Warning Code | Status | Notes |
|-------------|--------|-------|
| `speckit.constitution_flattened` | **OBSOLETE per D-03** | Remove -- ConstitutionNode replaces flattening |
| `speckit.no_technical_plan` | Keep | constraints[] empty when tech plan missing |
| `speckit.user_stories_flattened` | Keep | user story format detected in specification.md |
| `speckit.tasks_not_mapped` | Keep | tasks.md exists but not correlated |
| `speckit.clarify_answers_lost` | Keep | clarify Q&A section detected |
| `speckit.status_inferred` | Keep | status derived from task completion ratio |
| `speckit.no_acceptance_criteria` | Keep | no checklist in specification.md |
| `speckit.constitution_missing` | Keep | no constitution.md found |
| `speckit.source_drift` | Keep | source file checksum changed |
| `speckit.task_unmatched` | **NEW per D-10** | orphan tasks not matched to any feature |
| `speckit.feature_boundary_heuristic` | **NEW (recommended)** | feature detection used fallback pattern |

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | SpecKit specification.md uses `## Feature N:` as primary feature heading pattern | Architecture Patterns | Feature detection regex may miss features; mitigated by fallback detection |
| A2 | Tasks.md uses markdown checkbox format (`- [x]` / `- [ ]`) for completion tracking | Code Examples | Status inference logic would need different parsing if format differs |
| A3 | Technical-plan.md contains constraints under headings like "## Constraints" or "## Architecture" | Code Examples | Constraint extraction heuristic may miss constraints in different sections |
| A4 | The round_trip_test harness's SKIP_FIELDS set is sufficient for SpecKit nodes | Architecture Patterns | May need additional skip fields for SpecKit-specific metadata |

## Open Questions

1. **Directory name: .specify/ vs .speckit/**
   - What we know: The real GitHub spec-kit project uses `.speckit/` (PR #86). Our parser spec documents `.specify/`.
   - What's unclear: Which name the ironspec project should primarily target.
   - Recommendation: Detect both. Use `.specify/` as primary per existing docs. Document `.speckit/` as alternative. [VERIFIED: github.com/github/spec-kit/issues/38]

2. **Feature heading format variety**
   - What we know: The spec-template uses user story format with priorities (P1, P2, P3), not necessarily "## Feature N:" headings.
   - What's unclear: How much variation exists in real SpecKit specifications.
   - Recommendation: Support both numbered ("## Feature 1:", "## 1.") and named ("## User Authentication") h2 headings. Named features get auto-numbered IDs. [ASSUMED]

3. **ConstitutionNode principles extraction granularity**
   - What we know: Constitution template uses numbered principles with bold headings and subsections.
   - What's unclear: Whether to extract just principle titles or include rationale text.
   - Recommendation: Extract full principle text (title + body under each principle) to maximize fidelity. The principles[] list on ConstitutionNode holds strings, so concatenate title and body. [ASSUMED]

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.3 |
| Config file | pyproject.toml [tool.pytest.ini_options] |
| Quick run command | `pytest tests/test_speckit_parser.py -x` |
| Full suite command | `pytest tests/ -x` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| PARS-02 | Parser extracts one PhaseNode per feature | unit | `pytest tests/test_speckit_parser.py::test_feature_extraction -x` | Wave 0 |
| PARS-02 | Parser creates ConstitutionNode from constitution.md | unit | `pytest tests/test_speckit_parser.py::test_constitution_node -x` | Wave 0 |
| PARS-02 | Parser creates TaskNodes from tasks.md | unit | `pytest tests/test_speckit_parser.py::test_task_extraction -x` | Wave 0 |
| EMIT-02 | Emitter produces valid .specify/ structure | unit | `pytest tests/test_speckit_emitter.py::test_emit_structure -x` | Wave 0 |
| EMIT-02 | Emitter writes provenance footer | unit | `pytest tests/test_speckit_emitter.py::test_provenance_footer -x` | Wave 0 |
| TRIP-02 | Round-trip produces zero unexplained diffs | integration | `pytest tests/test_speckit_roundtrip.py::test_roundtrip_lossless -x` | Wave 0 |
| TRIP-04 | 5 specs pass Gate 2 | integration | `pytest tests/test_speckit_roundtrip.py::TestGate2 -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `pytest tests/test_speckit_parser.py tests/test_speckit_emitter.py -x`
- **Per wave merge:** `pytest tests/ -x`
- **Phase gate:** Full suite green before verify

### Wave 0 Gaps
- [ ] `tests/test_speckit_parser.py` -- covers PARS-02
- [ ] `tests/test_speckit_emitter.py` -- covers EMIT-02
- [ ] `tests/test_speckit_roundtrip.py` -- covers TRIP-02, TRIP-04
- [ ] `tests/conftest.py` -- add speckit fixture builders (speckit_project_tree, speckit_minimal_tree)
- [ ] `tests/fixtures/speckit/` -- synthetic .specify/ directories for Gate 2

## Sources

### Primary (HIGH confidence)
- `src/ironspec/parsers/gsd.py` -- Structural reference for parser API, registry usage, node creation [VERIFIED: codebase]
- `src/ironspec/emitters/gsd.py` -- Structural reference for emitter API, deep copy, provenance footer [VERIFIED: codebase]
- `src/ironspec/testing/round_trip.py` -- Round-trip harness with compare_nodes, SKIP_FIELDS [VERIFIED: codebase]
- `src/ironspec/models/constitution.py` -- ConstitutionNode with principles[] field [VERIFIED: codebase]
- `src/ironspec/models/base.py` -- IRNode base, validators, CURRENT_SCHEMA_VERSION [VERIFIED: codebase]
- `docs/parser-speckit.md` -- SpecKit field mapping, detection heuristics, warning taxonomy [VERIFIED: codebase, NOTE: constitution section outdated per D-03]
- `docs/emitters.md` -- SpecKit emitter field mapping, round-trip fidelity expectations [VERIFIED: codebase]
- `docs/validation-protocol.md` -- Gate 2 process and pass criteria [VERIFIED: codebase]
- `.planning/phases/04-speckit-parser-emitter/04-CONTEXT.md` -- Locked decisions D-01 through D-16 [VERIFIED: codebase]

### Secondary (MEDIUM confidence)
- [github.com/github/spec-kit](https://github.com/github/spec-kit) -- Real SpecKit templates for constitution, specification, plan, tasks [VERIFIED: web fetch of template files]
- [github.com/github/spec-kit/issues/38](https://github.com/github/spec-kit/issues/38) -- .specify/ to .speckit/ directory rename [VERIFIED: web fetch]

### Tertiary (LOW confidence)
- None

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- same stack as Phase 3, no new dependencies needed
- Architecture: HIGH -- mirrors GSD parser/emitter with well-documented decisions in CONTEXT.md
- Pitfalls: HIGH -- informed by Phase 3 experience and explicit CONTEXT.md overrides

**Research date:** 2026-04-18
**Valid until:** 2026-05-18 (stable; SpecKit format unlikely to change in 30 days)
