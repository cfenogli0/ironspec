# Phase 4: SpecKit Parser & Emitter - Pattern Map

**Mapped:** 2026-04-18
**Files analyzed:** 16 new/modified files
**Analogs found:** 16 / 16

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `src/ironspec/parsers/speckit.py` | parser-entry | file-I/O + transform | `src/ironspec/parsers/gsd.py` | exact |
| `src/ironspec/parsers/_specification.py` | parser-submodule | transform | `src/ironspec/parsers/_roadmap.py` | exact |
| `src/ironspec/parsers/_constitution.py` | parser-submodule | transform | `src/ironspec/parsers/_roadmap.py` | role-match |
| `src/ironspec/parsers/_tasks.py` (speckit) | parser-submodule | transform | `src/ironspec/parsers/_plan.py` | role-match |
| `src/ironspec/parsers/_technical_plan.py` | parser-submodule | transform | `src/ironspec/parsers/_roadmap.py` | role-match |
| `src/ironspec/parsers/__init__.py` | config | -- | `src/ironspec/parsers/__init__.py` | exact |
| `src/ironspec/emitters/speckit.py` | emitter-entry | transform + file-I/O | `src/ironspec/emitters/gsd.py` | exact |
| `src/ironspec/emitters/_specification.py` (emit) | emitter-submodule | transform | `src/ironspec/emitters/_roadmap.py` | exact |
| `src/ironspec/emitters/_constitution.py` (emit) | emitter-submodule | transform | `src/ironspec/emitters/_roadmap.py` | role-match |
| `src/ironspec/emitters/_tasks.py` (emit) | emitter-submodule | transform | `src/ironspec/emitters/_plan.py` | role-match |
| `src/ironspec/emitters/_technical_plan.py` (emit) | emitter-submodule | transform | `src/ironspec/emitters/_roadmap.py` | role-match |
| `src/ironspec/emitters/__init__.py` | config | -- | `src/ironspec/emitters/__init__.py` | exact |
| `tests/test_speckit_parser.py` | test | request-response | `tests/test_gsd_parser.py` | exact |
| `tests/test_speckit_emitter.py` | test | request-response | `tests/test_gsd_roundtrip.py` | role-match |
| `tests/test_speckit_roundtrip.py` | test | request-response | `tests/test_gsd_roundtrip.py` | exact |
| `tests/conftest.py` | config/fixture | -- | `tests/conftest.py` | exact |

## Pattern Assignments

### `src/ironspec/parsers/speckit.py` (parser-entry, file-I/O + transform)

**Analog:** `src/ironspec/parsers/gsd.py`

**Imports pattern** (lines 1-27):
```python
from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    ConstitutionNode,
    ContextNode,
    PhaseNode,
    SpecNode,
    TaskNode,
)
from ironspec.models.warnings import AcceptanceCriterion, ParseWarning
from ironspec.parsers._registry import Registry, create_raw_import, file_checksum
```

**Detection function pattern** (gsd.py lines 30-55):
```python
def detect_gsd(root: Path) -> dict:
    """Check if root is a GSD project.
    Returns: {"tool": "gsd", "confidence": "high"|"low"|"none"}
    """
    planning = root / ".planning"
    has_roadmap = (planning / "ROADMAP.md").is_file()
    has_phases_dir = (planning / "phases").is_dir()
    # ... heuristic checks ...
    if has_roadmap and has_phases_dir and has_plan:
        return {"tool": "gsd", "confidence": "high"}
```
SpecKit adaptation: detect `.specify/` (primary) or `.speckit/` (fallback). Require `specification.md` for high confidence.

**Project slug derivation** (gsd.py lines 58-63):
```python
def _project_slug(root: Path, roadmap_title: str | None = None) -> str:
    if roadmap_title:
        slug = re.sub(r"[^a-z0-9]+", "-", roadmap_title.lower()).strip("-")
        if slug:
            return slug
    return root.name.lower().replace(" ", "-")
```

**Main entry point pattern** (gsd.py lines 117-425):
```python
def parse_gsd_project(
    root: Path,
    registry_path: Optional[Path] = None,
) -> list:
    """Parse a full GSD .planning/ directory into an IR node tree."""
    planning = root / ".planning"
    # ... directory validation ...
    if registry_path is None:
        registry_path = planning / ".ironspec-registry.json"
    registry = Registry.load(registry_path)
    project_slug = _project_slug(root)
    nodes = []
    all_warnings: list[ParseWarning] = []
    # ... parse files, build nodes, correlate children ...
    return nodes
```
Key structural elements to replicate:
- Registry load at top, save at bottom
- `seen_paths` set for registry pruning
- Build SpecNode last (after children are known)
- Append SpecNode to flat `nodes` list at the end

**SpecNode construction** (gsd.py lines 206-223):
```python
spec_node = SpecNode(
    id=f"gsd-{project_slug}-spec",
    title=title,
    schema_version=CURRENT_SCHEMA_VERSION,
    type="spec",
    status="in_progress",
    goal=overview[:500] if overview else title,
    context=overview or "",
    source_tool="gsd",
    source_file=str(roadmap_path.relative_to(root)),
    imported_at=datetime.now(timezone.utc),
    derived_from=roadmap_raw_import_id,
    acceptance_criteria=criteria,
    extensions={"tool": "gsd", "data": ext_data},
)
```
SpecKit adaptation: `source_tool="speckit"`, `id=f"speckit-{project_slug}-spec"`.

**PhaseNode construction** (gsd.py lines 390-414):
```python
phase_node = PhaseNode(
    id=phase_id,
    title=phase_entry["title"] if phase_entry else phase_slug,
    schema_version=CURRENT_SCHEMA_VERSION,
    type="phase",
    status=phase_entry.get("status", "draft") if phase_entry else "draft",
    goal=phase_goal,
    source_tool="gsd",
    source_file=str(phase_dir.relative_to(root)),
    imported_at=datetime.now(timezone.utc),
    derived_from=derived_from,
    children=phase_children,
    acceptance_criteria=phase_sc,
    extensions={"tool": "gsd", "data": {"phase_number": padded, "phase_slug": phase_slug}},
    parse_warnings=[w.model_dump() for w in phase_warnings],
)
```
SpecKit adaptation: `source_tool="speckit"`, add `governed_by=[constitution_node.id]` per D-01, `constraints=` from technical-plan.md per D-02.

**Two-level API pattern** (gsd.py lines 428-534):
```python
def parse_gsd_phase(phase_dir: Path, root: Path | None = None) -> list:
    """Parse a single GSD phase directory into IR nodes."""
    # ... similar to main entry but scoped to one phase, no SpecNode ...
```
SpecKit equivalent: `parse_speckit_feature()` for single-feature extraction.

---

### `src/ironspec/parsers/_specification.py` (parser-submodule, transform)

**Analog:** `src/ironspec/parsers/_roadmap.py`

**Section extraction pattern** (_roadmap.py lines 8-22):
```python
def extract_overview(body: str) -> str:
    match = re.search(
        r"##\s+Overview\s*\n(.*?)(?=\n##\s|\Z)", body, re.DOTALL
    )
    if match:
        return match.group(1).strip()
    return ""
```
Adapt for feature boundary detection: `## Feature N: Title` or `## N. Title` headings in specification.md.

**Phase extraction from headings** (_roadmap.py lines 34-108):
```python
def extract_phases_from_roadmap(roadmap_text: str) -> list[dict]:
    """Extract phase entries from ROADMAP.md."""
    phases: list[dict] = []
    detail_pattern = re.compile(
        r"###\s*Phase\s+([\d.]+):\s*(.+?)\n"
        r"(.*?)(?=\n###\s*Phase|\n##[^#]|\Z)",
        re.DOTALL,
    )
    for match in detail_pattern.finditer(roadmap_text):
        phase_num = match.group(1)
        title = match.group(2).strip()
        body = match.group(3).strip()
        # ... extract sub-fields ...
```
Adapt for `## Feature N: Title` boundaries in specification.md. Return list of dicts with `number`, `title`, `body` per feature.

**Field extraction helper** (_roadmap.py lines 111-121):
```python
def _extract_field(body: str, field_name: str) -> str | None:
    pattern = re.compile(
        rf"\*\*{field_name}\*\*\s*:?\s*(.*?)(?=\n\*\*|\n>|\n##|\Z)",
        re.DOTALL,
    )
    match = pattern.search(body)
    if not match:
        return None
    value = match.group(1).strip()
    return value if value else None
```

---

### `src/ironspec/parsers/_constitution.py` (parser-submodule, transform)

**Analog:** `src/ironspec/parsers/_roadmap.py` (section extraction) + `src/ironspec/models/constitution.py` (target model)

**ConstitutionNode model** (constitution.py lines 1-15):
```python
class ConstitutionNode(IRNode):
    """Governance/principles document node."""
    type: Literal["constitution"] = "constitution"
    principles: list[str] = []
```

**Frontmatter reading pattern** (gsd.py lines 170-171):
```python
fm, body = read_frontmatter(roadmap_path)
title = fm.get("title", "")
```
Apply to constitution.md to get title and body for principle extraction.

**Node construction with extensions** (gsd.py lines 206-223):
```python
# Adapt for ConstitutionNode:
node = ConstitutionNode(
    id=f"speckit-{project_slug}-constitution",
    title=fm.get("title", "Project Constitution"),
    schema_version=CURRENT_SCHEMA_VERSION,
    type="constitution",
    status="done",
    source_tool="speckit",
    source_file=str(constitution_path.relative_to(root)),
    imported_at=datetime.now(timezone.utc),
    derived_from=raw_import_id,
    principles=extracted_principles,
    extensions={"tool": "speckit", "data": {"section_count": len(sections)}},
)
```

---

### `src/ironspec/parsers/_tasks.py` (speckit, parser-submodule, transform)

**Analog:** `src/ironspec/parsers/_plan.py` (TaskNode creation pattern)

**TaskNode construction** (_plan.py lines 332-349):
```python
tn = TaskNode(
    id=task_id,
    title=td.get("name") or f"Task {idx + 1}",
    schema_version=CURRENT_SCHEMA_VERSION,
    type="task",
    status="draft",
    goal="",
    source_tool="gsd",
    source_file=str(plan_path),
    imported_at=now,
    derived_from=raw_import_id,
    description=td.get("action") or "",
    acceptance_criteria=criteria,
    extensions={"tool": "gsd", "data": task_ext_data},
)
```
SpecKit adaptation: `source_tool="speckit"`, `id=f"speckit-{project_slug}-task-{feature_num}-{task_idx}"`. Status from checkbox: `[x]` = done, `[ ]` = draft.

**ParseWarning construction** (_plan.py lines 306-314):
```python
warnings.append(
    ParseWarning(
        code="gsd.malformed_task_block",
        field="task",
        severity="error",
        message=f"Malformed XML in task block {idx + 1}",
        source_excerpt=td.get("raw", "")[:200],
    )
)
```
SpecKit uses: `speckit.task_unmatched` (severity: info) for orphan tasks per D-10.

---

### `src/ironspec/parsers/_technical_plan.py` (parser-submodule, transform)

**Analog:** `src/ironspec/parsers/_roadmap.py` (section extraction with regex)

**Section extraction** (_roadmap.py lines 124-150):
```python
def _extract_success_criteria(body: str) -> list[str]:
    pattern = re.compile(
        r"\*\*Success Criteria\*\*.*?\n((?:\s+\d+\..+\n?)+)",
        re.DOTALL,
    )
    match = pattern.search(body)
    if not match:
        return []
    lines = match.group(1).strip().split("\n")
    criteria = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if not re.match(r"^\d+\.\s", stripped):
            break
        criteria.append(re.sub(r"^\d+\.\s*", "", stripped).strip())
    return criteria
```
Adapt for extracting constraints from `## Constraints` or `## Architecture` sections in technical-plan.md. Return `list[str]` for PhaseNode.constraints per D-02.

---

### `src/ironspec/emitters/speckit.py` (emitter-entry, transform + file-I/O)

**Analog:** `src/ironspec/emitters/gsd.py`

**Imports and EmitResult** (gsd.py lines 1-29):
```python
from __future__ import annotations

import copy
import re
from dataclasses import dataclass, field
from pathlib import Path

from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.warnings import EmitWarning


@dataclass
class EmitResult:
    """Result of an emit operation."""
    output_files: list[str] = field(default_factory=list)
    warnings: list[EmitWarning] = field(default_factory=list)
    success: bool = True
```

**Provenance footer** (gsd.py lines 33-49):
```python
PROVENANCE_TEMPLATE = """
---
*IronSpec Provenance: source_tool={source_tool}, node={node_id}, schema={schema_version}*
"""

def build_provenance_footer(node) -> str:
    source_tool = node.source_tool
    if hasattr(source_tool, "value"):
        source_tool = source_tool.value
    return PROVENANCE_TEMPLATE.format(
        source_tool=source_tool,
        node_id=node.id,
        schema_version=node.schema_version,
    )
```
Reuse directly (import from gsd.py or extract to shared utility).

**Entry point with deep copy** (gsd.py lines 96-112):
```python
def emit_gsd(
    nodes: list,
    output_path: Path,
    overwrite: bool = False,
) -> EmitResult:
    # EMIT-05: read-only guarantee via deep copy
    nodes = copy.deepcopy(nodes)

    result = EmitResult()
    planning = output_path / ".planning"

    if overwrite and planning.exists():
        shutil.rmtree(planning)
    if planning.exists():
        raise FileExistsError(f".planning/ already exists at {output_path}")

    planning.mkdir(parents=True)
```
SpecKit adaptation: output to `.specify/` with 4 files (specification.md, constitution.md, technical-plan.md, tasks.md).

**Node indexing pattern** (gsd.py lines 129-156):
```python
nodes_by_id: dict[str, object] = {}
spec_nodes = []
phase_nodes = []
# ... etc ...
for n in nodes:
    nodes_by_id[n.id] = n
    if _is_raw_import(n):
        continue
    if n.type == "spec":
        spec_nodes.append(n)
    elif n.type == "phase":
        phase_nodes.append(n)
```
SpecKit additionally indexes: `constitution_nodes`, `task_nodes`.

**Helper: _ext_data** (gsd.py lines 52-61):
```python
def _ext_data(node) -> dict:
    ext = node.extensions
    if ext is None:
        return {}
    if isinstance(ext, dict):
        return ext.get("data", {})
    if hasattr(ext, "data"):
        return ext.data
    return {}
```

**Helper: _is_raw_import** (gsd.py lines 74-79):
```python
def _is_raw_import(node) -> bool:
    if node.type != "context":
        return False
    data = _ext_data(node)
    return data.get("raw_import", False) is True
```

---

### `src/ironspec/emitters/_specification.py` (emitter-submodule, transform)

**Analog:** `src/ironspec/emitters/_roadmap.py`

**Markdown generation pattern** (_roadmap.py lines 8-94):
```python
def emit_roadmap(spec_node, phase_nodes: list) -> str:
    lines: list[str] = []
    lines.append(f"# {spec_node.title}")
    lines.append("")
    # ... build sections ...
    return "\n".join(lines)
```
Adapt for specification.md: emit `# Title`, then `## Feature N: {title}` sections from PhaseNodes, with acceptance criteria and scope subsections.

---

### `src/ironspec/emitters/_constitution.py` (emitter-submodule, transform)

**Analog:** `src/ironspec/emitters/_roadmap.py` (markdown generation)

Use the same `lines: list[str]` pattern. Emit from ConstitutionNode: title heading, principles as numbered list, constraints section if applicable.

---

### `src/ironspec/emitters/_tasks.py` (emitter-submodule, transform)

**Analog:** `src/ironspec/emitters/_plan.py` (task emission)

**Task emission** (_plan.py lines 101-170):
```python
for tn in task_nodes:
    task_data = _ext_data(tn)
    # ... build task block ...
    lines.append(f"<task {attrs}>")
    lines.append(f"  <name>{tn.title}</name>")
```
SpecKit adaptation: emit markdown checkboxes instead of XML. Format: `- [x] [T-NNN] {title}` (done) or `- [ ] [T-NNN] {title}` (not done). Group under `## Feature N: Title` headings.

---

### `src/ironspec/emitters/_technical_plan.py` (emitter-submodule, transform)

**Analog:** `src/ironspec/emitters/_roadmap.py` (section generation)

Emit from PhaseNode.constraints + extensions.data. Produce `## Constraints` section with bullet list, `## Stack` and `## Architecture` if data available.

---

### `src/ironspec/parsers/__init__.py` (config, updated)

**Analog:** `src/ironspec/parsers/__init__.py` (current)

**Current content** (lines 1-5):
```python
"""IronSpec parser package - public API."""
from ironspec.parsers.gsd import detect_gsd, parse_gsd_phase, parse_gsd_project
__all__ = ["parse_gsd_project", "parse_gsd_phase", "detect_gsd"]
```
Add: `from ironspec.parsers.speckit import detect_speckit, parse_speckit_project` and extend `__all__`.

---

### `src/ironspec/emitters/__init__.py` (config, updated)

**Analog:** `src/ironspec/emitters/__init__.py` (current)

**Current content** (lines 1-4):
```python
"""IronSpec emitter package - public API."""
from ironspec.emitters.gsd import EmitResult, emit_gsd
__all__ = ["emit_gsd", "EmitResult"]
```
Add: `from ironspec.emitters.speckit import emit_speckit` and extend `__all__`.

---

### `tests/test_speckit_parser.py` (test)

**Analog:** `tests/test_gsd_parser.py`

Follow same structure: import models, create fixture directories with `tmp_path`, call parser function, assert on node types and field values.

---

### `tests/test_speckit_roundtrip.py` (test)

**Analog:** `tests/test_gsd_roundtrip.py`

**Round-trip test pattern** (test_gsd_roundtrip.py lines 229-277):
```python
class TestGsdRoundTrip:
    def test_round_trip_returns_report(self, gsd_project_tree: Path):
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=gsd_project_tree,
        )
        assert isinstance(report, RoundTripReport)
        assert report.node_count_original > 0
```
SpecKit adaptation: `parse_fn=parse_speckit_project`, `emit_fn=emit_speckit`, `source_dir=speckit_project_tree`.

**Gate 2 class pattern** (test_gsd_roundtrip.py lines 617-713):
```python
class TestGate2:
    def _run_roundtrip(self, source_dir: Path) -> RoundTripReport:
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project
        return round_trip_test(parse_fn=parse_gsd_project, emit_fn=emit_gsd, source_dir=source_dir)

    def _assert_gate2(self, report: RoundTripReport, label: str):
        assert report.node_count_original > 0, f"[{label}] No nodes parsed"
        assert report.node_count_round_tripped > 0, f"[{label}] No nodes after round-trip"
        if not report.passed:
            for d in report.unexplained_diffs:
                print(f"  [{label}] UNEXPLAINED: ...")
        assert report.passed, f"[{label}] Gate 2 failed: ..."
```

**Synthetic fixture builder pattern** (test_gsd_roundtrip.py lines 431-521):
```python
def _build_synthetic_decimal_phases(base: Path) -> Path:
    planning = base / ".planning"
    planning.mkdir(parents=True)
    (planning / "ROADMAP.md").write_text("...", encoding="utf-8")
    # ... create subdirectories and files ...
    return base
```
Adapt for `.specify/` directory structures with specification.md, constitution.md, technical-plan.md, tasks.md.

---

### `tests/conftest.py` (config/fixture, updated)

**Analog:** `tests/conftest.py` (current)

**Fixture pattern** (conftest.py lines 10-101):
```python
@pytest.fixture
def gsd_project_tree(tmp_path: Path) -> Path:
    """Create a realistic GSD project directory tree."""
    planning = tmp_path / ".planning"
    planning.mkdir()
    (planning / "ROADMAP.md").write_text("...", encoding="utf-8")
    # ... create phase dirs and files ...
    return tmp_path
```
Add `speckit_project_tree` and `speckit_minimal_tree` fixtures following same pattern but building `.specify/` directories.

---

## Shared Patterns

### Raw Import Creation
**Source:** `src/ironspec/parsers/_registry.py` lines 73-109
**Apply to:** `src/ironspec/parsers/speckit.py`
```python
from ironspec.parsers._registry import Registry, create_raw_import, file_checksum

# D-16: ONE raw import per project (not per file)
# Adaptation needed: create_raw_import is per-file.
# For SpecKit, create a single ContextNode manually with per-file checksums
# in extensions.data.checksums.
raw_import = ContextNode(
    id=f"raw-speckit-{project_slug}-{timestamp[:10]}",
    # ...
    extensions={
        "tool": "speckit",
        "data": {
            "raw_import": True,
            "checksums": {fname: file_checksum(fpath) for fname, fpath in files.items()},
            "source_files": [str(f) for f in source_files],
        },
    },
)
```

### Provenance Footer
**Source:** `src/ironspec/emitters/gsd.py` lines 33-49
**Apply to:** All emitter submodules (speckit.py, _specification.py, _constitution.py, _tasks.py, _technical_plan.py)
```python
from ironspec.emitters.gsd import build_provenance_footer

content += build_provenance_footer(node)
```

### Deep Copy for Read-Only Guarantee (EMIT-05)
**Source:** `src/ironspec/emitters/gsd.py` line 111
**Apply to:** `src/ironspec/emitters/speckit.py`
```python
nodes = copy.deepcopy(nodes)
```

### _ext_data Helper
**Source:** `src/ironspec/emitters/gsd.py` lines 52-61
**Apply to:** All emitter submodules
```python
def _ext_data(node) -> dict:
    ext = node.extensions
    if ext is None:
        return {}
    if isinstance(ext, dict):
        return ext.get("data", {})
    if hasattr(ext, "data"):
        return ext.data
    return {}
```

### ParseWarning / EmitWarning Construction
**Source:** `src/ironspec/models/warnings.py` (model) + `src/ironspec/parsers/_plan.py` lines 306-314 (usage)
**Apply to:** All parser and emitter modules
```python
from ironspec.models.warnings import ParseWarning, EmitWarning

# Parser warnings
ParseWarning(
    code="speckit.task_unmatched",
    field="task",
    severity="info",
    message=f"Task '{task.title}' not matched to any feature",
    source_excerpt=None,
)

# Emitter warnings
EmitWarning(
    code="speckit.inexpressible_field",
    field="governed_by",
    severity="info",
    message="governed_by edges not expressible in SpecKit format",
)
```

### Round-Trip Test Harness
**Source:** `src/ironspec/testing/round_trip.py` lines 243-310
**Apply to:** `tests/test_speckit_roundtrip.py`
```python
from ironspec.testing.round_trip import round_trip_test, RoundTripReport

report = round_trip_test(
    parse_fn=parse_speckit_project,
    emit_fn=emit_speckit,
    source_dir=speckit_project_tree,
)
assert report.passed
```
Note: `round_trip_test` calls `parse_fn(source_dir, registry_path=...)` so `parse_speckit_project` must accept `registry_path` kwarg.

### Frontmatter I/O
**Source:** `src/ironspec/io/frontmatter.py` lines 18-42 (read) and 54-68 (write)
**Apply to:** All parser submodules (read) and emitter submodules (write)
```python
from ironspec.io.frontmatter import read_frontmatter, write_frontmatter

# Reading
fm, body = read_frontmatter(constitution_path)
title = fm.get("title", "Project Constitution")

# Writing
write_frontmatter(output_path, {"title": node.title}, body_with_footer)
```

### Node ID Naming Convention
**Source:** `src/ironspec/parsers/gsd.py` (various)
**Apply to:** All SpecKit parser modules

| GSD Pattern | SpecKit Equivalent |
|---|---|
| `gsd-{slug}-spec` | `speckit-{slug}-spec` |
| `gsd-{slug}-phase-{padded}` | `speckit-{slug}-feature-{num}` |
| `gsd-{slug}-task-{phase}-{plan}-{idx}` | `speckit-{slug}-task-{feature_num}-{idx}` |
| `raw-gsd-{slug}-{stem}-{date}` | `raw-speckit-{slug}-{date}` (one per project) |
| N/A | `speckit-{slug}-constitution` |

## No Analog Found

No files lack an analog. All 16 files map directly to Phase 3 GSD parser/emitter counterparts. The ConstitutionNode is new domain logic but follows the same structural patterns (node construction, section extraction, markdown emission).

## Metadata

**Analog search scope:** `src/ironspec/parsers/`, `src/ironspec/emitters/`, `src/ironspec/testing/`, `src/ironspec/io/`, `src/ironspec/models/`, `tests/`
**Files scanned:** 18 existing files read for pattern extraction
**Pattern extraction date:** 2026-04-18
