# Phase 1: IR Schema & Validation Script - Research

**Researched:** 2026-03-27
**Domain:** IR schema design, YAML frontmatter validation, manual spec translation methodology
**Confidence:** HIGH

## Summary

Phase 1 is a schema stabilization and validation phase -- no package scaffolding, no CLI framework, no parser implementation. The deliverables are: (1) a stable IR schema document justified by real spec data, (2) a standalone Python validation script that reports field coverage and extension thresholds, and (3) 10 manually translated specs that prove schema stability (Gate 1). The constitution-as-node design (SCHM-05) is included in the schema but only observational data is gathered -- the keep/kill verdict is deferred to Phase 2.

The existing design docs (`docs/ir-schema.md`, `docs/parser-gsd.md`, `docs/parser-speckit.md`, `docs/emitters.md`, `docs/validation-protocol.md`) are the starting material. This phase iterates on what is written, not starting from scratch. The validation script is a standalone `.py` file that parses YAML frontmatter from manually-translated IR documents and reports coverage metrics.

**Primary recommendation:** Structure work as three waves: (1) schema refinement against initial test specs, (2) validation script implementation, (3) Gate 1 execution with all 10 specs. Constitution data gathering runs alongside throughout.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** IR documents use YAML frontmatter + markdown body (Obsidian-native). Frontmatter = structured fields, body = context/narrative.
- **D-02:** Pydantic model (Phase 2) is the authoritative schema definition. JSON Schema auto-exported from pydantic for machine-readable validation without Python.
- **D-03:** `docs/ir-schema.md` remains as human documentation. The pydantic model and JSON Schema export are Phase 2 deliverables, not Phase 1.
- **D-04:** Standalone Python script (not a CLI subcommand). No package install required in Phase 1.
- **D-05:** Accepts single spec path by default. `--batch` flag for directory mode (auto-detect all specs in directory).
- **D-06:** Terminal table output for quick checks. `--report` flag writes full markdown coverage report.
- **D-07:** Coverage report includes: field name, mapping status (mapped/warned/unmapped/extension), confidence level, notes.
- **D-08:** Script detects extension fields crossing >30% appearance threshold and flags them for promotion decision.
- **D-09:** Script runs constitution-as-node mapping alongside constraint flattening and reports observations on both -- but does NOT produce a verdict. Data gathering only.
- **D-10:** 10 specs total: 7 real (personal repos + open source GSD/SpecKit projects), 3 synthetic (crafted for edge cases).
- **D-11:** Even GSD/SpecKit split (~5 each across the 10).
- **D-12:** Synthetic specs designed to cover edge cases that real specs don't hit (missing sections, unusual formatting, minimal viable specs).
- **D-13:** Phase 1 designs the schema WITH the constitution node type (`type: spec | constitution`, `governed_by` relationship). Schema includes it.
- **D-14:** Phase 1 gathers data: how does constitution mapping behave across the 10 test specs? Document observations.
- **D-15:** Keep/kill decision deferred to Phase 2. Once pydantic models and validation CLI exist, run real fidelity comparison: constitution node vs constraint flattening on 3+ SpecKit specs.
- **D-16:** Phase 2 kill criteria: (a) no measurable round-trip fidelity gain with real tooling, OR (b) `governed_by` wiring creates problems the pydantic model can't express cleanly.

### Claude's Discretion
- Exact terminal table formatting for validation script output
- Which specific open source GSD/SpecKit repos to source test specs from
- Synthetic spec design (which edge cases to target)
- How to structure the markdown coverage report

### Deferred Ideas (OUT OF SCOPE)
- JSON Schema export from pydantic -- Phase 2 deliverable
- Constitution keep/kill verdict -- Phase 2 gate after pydantic model exists
- Cross-tool re-import provenance research (W3C PROV-DM investigation) -- Phase 3 researcher flag
- Markdown AST parsing vs regex for structural extraction -- Phase 2/3 stack decision
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| SCHM-01 | IR schema defines typed fields with required/optional/recommended status | Existing `docs/ir-schema.md` has full field definitions and status reference table. Phase 1 stabilizes these against real spec data via Gate 1 manual translation. |
| SCHM-05 | Constitution modeled as separate node type (`type: spec \| constitution`) with `governed_by` relationship edge | Schema includes `type` field and `governed_by` relationship. Data gathering runs alongside Gate 1 translations. Keep/kill deferred to Phase 2. |
| SCHM-06 | Extension fields require written justification; fields in >30% of specs flagged for promotion decision | Validation script reports extension usage rates and flags threshold crossings. |
| VALD-02 | Validation script reports field coverage (mapped, warned, unmapped, extensions) against real specs | Standalone Python script with single-file and batch modes, terminal table + markdown report output. |
| VALD-03 | Validation script detects extension fields crossing >30% appearance threshold | Batch mode aggregates extension field appearance across specs and flags any crossing 30%. |
| VALD-04 | Validation script compares constitution-as-node fidelity vs constraint flattening | Script runs both mappings and reports observations. No verdict -- data gathering for Phase 2 decision. |
| VALD-05 | Gate 1 manual translation completed on 10 real specs with zero new field categories in final 3 | 10 specs (7 real, 3 synthetic), even GSD/SpecKit split, iterative translation with field tracking. |
</phase_requirements>

## Standard Stack

### Core

Phase 1 uses no external packages beyond what's already available in the Python environment. The validation script is standalone.

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Python | 3.13.11 | Runtime | Already installed, matches project constraint (3.11+) |
| PyYAML | 6.0.3 | YAML frontmatter parsing | Already installed, listed in project constraints |
| pytest | 9.0.2 | Test framework for validation script | Already installed, standard Python testing |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `argparse` | stdlib | CLI argument parsing for validation script | D-05: `--batch`, `--report` flags |
| `pathlib` | stdlib | Path handling | All file operations |
| `re` | stdlib | Frontmatter extraction regex | Parsing `---` delimited YAML from markdown |
| `json` | stdlib | Optional JSON output for machine consumption | If needed for downstream tooling |
| `datetime` | stdlib | Timestamp handling for `imported_at` fields | Validation of ISO 8601 dates |
| `collections.Counter` | stdlib | Extension field frequency tracking | >30% threshold detection (VALD-03) |
| `textwrap` | stdlib | Terminal table formatting | D-06: table output |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| PyYAML + regex for frontmatter | `python-frontmatter` | Cleaner API, but adds a dependency. Phase 1 decision (D-04) says no package install required. PyYAML is already available. |
| `argparse` | `click` | Click is cleaner but Phase 1 is a standalone script, not a CLI subcommand. argparse is stdlib. Click is Phase 2. |
| Manual table formatting | `tabulate` or `rich` | Better output, but adds dependencies. Use simple string formatting for Phase 1. |

**Installation:**
```bash
# No installation needed for Phase 1 -- all dependencies are either stdlib or already installed
# python-frontmatter will be needed in Phase 2 but is deferred
```

**Version verification:** Python 3.13.11, PyYAML 6.0.3, pytest 9.0.2 -- all confirmed available on the target machine.

## Architecture Patterns

### Recommended Project Structure

Phase 1 produces files, not a package. Structure reflects that.

```
ironspec/
├── docs/
│   └── ir-schema.md            # Updated schema (primary deliverable)
├── scripts/
│   └── validate_coverage.py    # Standalone validation script
├── test-specs/
│   ├── gsd/                    # Manually translated GSD specs
│   │   ├── 01-claude-os-inventory.md
│   │   ├── 02-claude-os-config.md
│   │   ├── 03-ironspec-schema.md
│   │   └── ...
│   ├── speckit/                # Manually translated SpecKit specs
│   │   ├── 01-spec-kit-feature-a.md
│   │   └── ...
│   ├── synthetic/              # Edge case specs
│   │   ├── minimal-viable.md
│   │   ├── missing-sections.md
│   │   └── unusual-formatting.md
│   └── reports/                # Validation reports (generated)
│       ├── coverage-summary.md
│       └── constitution-observations.md
├── tests/
│   └── test_validate_coverage.py
└── obsidian/templates/         # Existing templates (reference)
```

### Pattern 1: YAML Frontmatter Parsing

**What:** Extract structured YAML from markdown files using `---` delimiters.
**When to use:** Every IR document read operation in the validation script.
**Example:**
```python
# Source: verified working on target machine (Python 3.13 + PyYAML 6.0.3)
import re
import yaml
from pathlib import Path

def parse_ir_document(path: Path) -> tuple[dict, str]:
    """Parse YAML frontmatter and markdown body from an IR document.

    Returns (frontmatter_dict, body_string).
    Raises ValueError if frontmatter is missing or malformed.
    """
    content = path.read_text(encoding="utf-8")
    match = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)$', content, re.DOTALL)
    if not match:
        raise ValueError(f"No YAML frontmatter found in {path}")

    frontmatter = yaml.safe_load(match.group(1))
    body = match.group(2)
    return frontmatter, body
```

### Pattern 2: Field Coverage Classification

**What:** Classify every field in a translated IR document against the schema definition.
**When to use:** Core logic of the validation script.
**Example:**
```python
# Field classification categories (from D-07)
MAPPING_STATUS = {
    "mapped": "Field present and populated with appropriate data",
    "warned": "Field present but populated with low confidence or partial data",
    "unmapped": "Field defined in schema but not populated from source",
    "extension": "Data present in source but mapped to extensions (no IR equivalent)",
}

# Schema field definitions with required/optional/recommended status
SCHEMA_FIELDS = {
    # Identity
    "id": {"required": True, "type": "string"},
    "title": {"required": True, "type": "string"},
    "version": {"required": True, "type": "string"},
    "schema_version": {"required": True, "type": "string"},
    # Intent
    "goal": {"required": True, "type": "string"},
    "context": {"required": False, "recommended": True, "type": "string"},
    # Acceptance
    "acceptance_criteria": {"required": True, "type": "list[dict]"},
    # Scope
    "in_scope": {"required": False, "recommended": True, "type": "list[str]"},
    "out_of_scope": {"required": False, "recommended": True, "type": "list[str]"},
    "constraints": {"required": False, "recommended": True, "type": "list[str]"},
    # Relationships
    "depends_on": {"required": False, "type": "list[str]"},
    "related": {"required": False, "type": "list[str]"},
    "derived_from": {"required": "if_parsed", "type": "string"},
    "supersedes": {"required": False, "type": "string"},
    "governed_by": {"required": False, "type": "list[str]"},  # SCHM-05
    # State
    "status": {"required": True, "type": "enum", "values": ["draft", "ready", "in_progress", "blocked", "done", "deprecated"]},
    "blocked_by": {"required": "if_blocked", "type": "string"},
    # Provenance
    "source_tool": {"required": True, "type": "enum", "values": ["gsd", "speckit", "bmad", "openspec", "native", "unknown"]},
    "source_file": {"required": "if_parsed", "type": "string"},
    "imported_at": {"required": "if_parsed", "type": "datetime"},
    "last_validated": {"required": False, "type": "datetime"},
    "author": {"required": False, "type": "string"},
    # Type (SCHM-05)
    "type": {"required": True, "type": "enum", "values": ["spec", "constitution"]},
    # Emit
    "emit_targets": {"required": False, "type": "list[dict]"},
    # Warnings
    "parse_warnings": {"required": False, "type": "list[dict]"},
    "emit_warnings": {"required": False, "type": "list[dict]"},
    # Extensions
    "extensions": {"required": False, "type": "dict"},
}
```

### Pattern 3: Extension Threshold Detection

**What:** Track extension field frequency across batch of specs and flag >30% appearance.
**When to use:** Batch mode (`--batch`) aggregation (VALD-03, SCHM-06).
**Example:**
```python
from collections import Counter

def detect_promotion_candidates(
    specs: list[dict], threshold: float = 0.30
) -> list[dict]:
    """Find extension fields appearing in >threshold fraction of specs.

    Returns list of {field, count, percentage, recommendation} dicts.
    """
    total = len(specs)
    ext_counter = Counter()

    for spec in specs:
        extensions = spec.get("extensions", {})
        if isinstance(extensions, dict):
            data = extensions.get("data", extensions)
            for key in data:
                ext_counter[key] += 1

    candidates = []
    for field, count in ext_counter.most_common():
        pct = count / total
        if pct >= threshold:
            candidates.append({
                "field": field,
                "count": count,
                "percentage": f"{pct:.0%}",
                "recommendation": "PROMOTE or REJECT with rationale",
            })
    return candidates
```

### Pattern 4: Constitution Observation Recording

**What:** For each spec, record what happens when constitution data is mapped as a separate node vs flattened into constraints.
**When to use:** During Gate 1 translation of SpecKit specs (D-09, D-14, VALD-04).
**Example:**
```python
# Constitution observation structure -- one per SpecKit spec translated
CONSTITUTION_OBSERVATION = {
    "spec_id": "speckit-feature-auth",
    "source_tool": "speckit",
    "has_constitution": True,
    "constitution_principles_count": 5,
    "constraints_after_flattening": [
        "Library-First: features must begin as standalone libraries",
        "TDD: tests written before implementation",
        # ...
    ],
    "constitution_node_fields": {
        "id": "const-speckit-project",
        "type": "constitution",
        "principles": ["...", "..."],
    },
    "governed_by_wiring": "speckit-feature-auth -> const-speckit-project",
    "observations": {
        "information_preserved_in_node": "Section headings, principle hierarchy, rationale paragraphs",
        "information_lost_in_flattening": "Section grouping, rationale behind principles",
        "information_lost_in_node": "None observed",
        "wiring_complexity": "Simple for single-project; unclear for multi-constitution governance",
    },
}
```

### Anti-Patterns to Avoid

- **Schema-first without data:** Do not finalize schema fields before translating at least 3-4 real specs. The whole point of Gate 1 is that real data drives the schema, not the other way around.
- **Premature extension promotion:** Do not promote an extension field to core because it appears in 1-2 specs. The >30% threshold exists for a reason. Document it, move on.
- **Constitution verdict in Phase 1:** D-09 explicitly says observations only. Do not produce a keep/kill verdict. Gather data, document it, let Phase 2 make the decision with real tooling.
- **Validation script as parser:** The validation script checks coverage and loss on *manually translated* IR documents. It is not a parser. It does not extract fields from GSD/SpecKit source files. Parser correctness testing belongs in Phases 3-4.
- **Over-engineering the script:** This is a standalone `.py` file, not a framework. No package structure, no abstract base classes, no plugin architecture. Those belong in Phase 2.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| YAML parsing | Custom YAML parser | `yaml.safe_load()` from PyYAML | YAML parsing is deceptively complex (multiline strings, anchors, aliases). PyYAML handles it correctly. |
| Frontmatter extraction | Multi-pass string splitting | Regex `^---\s*\n(.*?)\n---\s*\n(.*)$` with `re.DOTALL` | Simple, battle-tested pattern. `python-frontmatter` wraps this same approach. |
| Date validation | Custom ISO 8601 parser | `datetime.fromisoformat()` (Python 3.11+) | Handles ISO 8601 correctly including timezone offsets. |
| Terminal tables | Custom column alignment | Simple `str.ljust()` / `str.rjust()` formatting or `format()` spec | Good enough for Phase 1. `tabulate` or `rich` can replace in Phase 2 if needed. |

**Key insight:** Phase 1's validation script is intentionally simple -- it validates manually-translated documents, not auto-parsed ones. The complexity lives in the schema design and the manual translation process, not in the tooling.

## Common Pitfalls

### Pitfall 1: Kitchen-Sink Schema (from PITFALLS.md #1)
**What goes wrong:** Schema grows to accommodate every tool's idiosyncrasies. Fields get added "just in case."
**Why it happens:** Wanting to be comprehensive before seeing real data. Adding fields for one tool that no other tool uses.
**How to avoid:** Every field requires written justification citing real spec data. >30% appearance threshold for core promotion. Gate 1 on 10 real specs is the pressure test.
**Warning signs:** Schema has >30 fields before Gate 1 is complete. Fields added for one tool that no other tool uses.

### Pitfall 2: Extensions Bag Anti-Pattern (from PITFALLS.md #2)
**What goes wrong:** Unmapped fields get dumped into `extensions.data: {}` because it's easier than making a decision.
**Why it happens:** Path of least resistance during manual translation.
**How to avoid:** Written justification required for every extension field. Validation script reports extension usage rates. >30% threshold triggers mandatory promotion-or-rejection decision.
**Warning signs:** >50% of translated specs have non-empty extensions. Extensions contain data users actually query or depend on.

### Pitfall 3: Constitution Complexity Explosion (from PITFALLS.md #6)
**What goes wrong:** Constitution as separate node type adds complexity to every layer. The wiring is subtle and errors cascade.
**Why it happens:** Constitution is philosophically attractive but operationally expensive.
**How to avoid:** Phase 1 gathers data only (D-09). Keep constitution node schema minimal -- principles list, governance metadata, nothing else. Escape hatch is established: drop if Phase 2 data doesn't justify complexity.
**Warning signs:** Manual translation of constitution mapping takes longer than the spec itself. `governed_by` wiring feels forced on GSD specs.

### Pitfall 4: Familiarity Bias in Spec Selection
**What goes wrong:** Only testing specs you wrote. Schema fits your style but breaks on others' formatting.
**Why it happens:** Convenience -- your own specs are easy to access.
**How to avoid:** D-10 requires 7 real specs from personal repos AND open source. Use the IronSpec project's own GSD specs plus the claude-os GSD specs. Source SpecKit specs from `github/spec-kit` examples or create from real project descriptions.
**Warning signs:** All 10 specs look structurally identical. No surprising field categories appear at all (suspiciously clean).

### Pitfall 5: Validation Script Scope Creep
**What goes wrong:** The validation script becomes a proto-parser, extracting fields from source specs instead of analyzing manually-translated IR documents.
**Why it happens:** Blurred line between "validate IR coverage" and "parse source spec."
**How to avoid:** The script's input is always an IR document (YAML frontmatter + markdown body). It never reads GSD ROADMAP.md or SpecKit specification.md directly. Those are read by a human during manual translation.
**Warning signs:** Script has tool-specific logic (GSD heading parsing, SpecKit section detection).

## Code Examples

### Validation Script CLI Interface
```python
#!/usr/bin/env python3
"""IronSpec IR Coverage Validation Script.

Analyzes manually-translated IR documents for field coverage,
extension threshold detection, and constitution mapping observations.

Usage:
    python validate_coverage.py <spec_path>
    python validate_coverage.py --batch <directory>
    python validate_coverage.py --batch <directory> --report

Outputs:
    Terminal table (default)
    Markdown report (with --report flag)
"""
import argparse
import sys
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(
        description="Validate IR spec coverage and extension thresholds"
    )
    parser.add_argument("path", type=Path, help="Path to IR spec or directory")
    parser.add_argument("--batch", action="store_true", help="Process all .md files in directory")
    parser.add_argument("--report", action="store_true", help="Write markdown coverage report")

    args = parser.parse_args()

    if args.batch:
        specs = list(args.path.glob("**/*.md"))
        results = [analyze_spec(s) for s in specs]
        print_batch_summary(results)
        if args.report:
            write_report(results, args.path / "reports" / "coverage-summary.md")
    else:
        result = analyze_spec(args.path)
        print_single_summary(result)
        if args.report:
            write_report([result], args.path.parent / "reports" / f"{args.path.stem}-report.md")

if __name__ == "__main__":
    main()
```

### Terminal Table Output Format
```python
def print_single_summary(result: dict) -> None:
    """Print coverage table for a single spec.

    Example output:

    === Coverage: feat-auth-001 (User Authentication) ===

    Field                Status     Confidence  Notes
    ───────────────────  ─────────  ──────────  ──────────────────────
    id                   mapped     high
    title                mapped     high
    goal                 mapped     high
    context              mapped     medium      Inferred from description
    acceptance_criteria  mapped     high        3 criteria
    in_scope             unmapped   -           Not in GSD source
    out_of_scope         mapped     low         Inferred from constraints
    constraints          warned     low         Flattened from discuss phase
    depends_on           mapped     medium      Sequential inference
    extensions.waves     extension  -           GSD wave structure preserved

    Summary: 7 mapped | 1 warned | 1 unmapped | 1 extension
    Coverage: 70% mapped, 10% warned, 10% unmapped, 10% extension
    """
    ...
```

### Gate 1 Translation Tracking Spreadsheet
```python
# Track field stability across 10 translations
# The critical metric: zero new field categories in specs 8-10

TRANSLATION_LOG = {
    "spec_01": {
        "id": "gsd-claude-os-inventory",
        "source_tool": "gsd",
        "new_fields_discovered": ["type"],  # First time seeing this
        "fields_promoted": [],
        "fields_rejected": [],
        "extensions_used": {"gsd.waves": "wave execution structure"},
        "translation_notes": "Clean GSD phase, no surprises",
    },
    # ... specs 02-10
    "spec_08": {
        "new_fields_discovered": [],  # MUST be empty for Gate 1 pass
    },
    "spec_09": {
        "new_fields_discovered": [],  # MUST be empty for Gate 1 pass
    },
    "spec_10": {
        "new_fields_discovered": [],  # MUST be empty for Gate 1 pass
    },
}
```

## Test Spec Sourcing Strategy

### Real Specs (7 total, ~5 GSD / ~5 SpecKit split across all 10)

**GSD specs available locally:**
1. `claude-os` Phase 1 (Inventory) -- completed, has PLAN.md files. Path: `/Users/calibfenoglio/dev/cfenogli0/.planning/phases/01-inventory/`
2. `claude-os` Phase 2 (Config and Logging) -- in progress, has PLAN.md files. Path: `/Users/calibfenoglio/dev/cfenogli0/.planning/phases/02-config-and-logging-foundation/`
3. `ironspec` Phase 1 (this project) -- meta, but valid GSD structure. Path: `/Users/calibfenoglio/dev/cfenogli0/ironspec/.planning/`
4. Open source GSD projects from `gsd-build/get-shit-done` repo examples or community projects

**SpecKit specs -- need to be sourced:**
- `github/spec-kit` repo has templates and examples at `templates/spec-template.md`, `templates/constitution-template.md`
- Real SpecKit projects can be found via GitHub search for `.specify/specification.md`
- If insufficient real SpecKit specs exist, create realistic translations from actual project descriptions

### Synthetic Specs (3 total)

Edge cases that real specs are unlikely to hit:
1. **Minimal viable spec:** Only required fields populated (id, title, version, schema_version, goal, acceptance_criteria, status, source_tool). Tests that the schema works with minimum data.
2. **Missing sections spec:** A spec where recommended fields are absent (no context, no in_scope, no out_of_scope, no constraints). Tests graceful handling of sparse documents.
3. **Extension-heavy spec:** A spec with 5+ extension fields and unusual source tool data. Tests extension tracking and threshold detection.

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Flat markdown specs | YAML frontmatter + markdown body | Established in design docs | Machine-parseable metadata with human-readable content |
| Tool-specific formats | Canonical IR with known loss | This project | Cross-tool portability with explicit loss tracking |
| Silent field drops | Warning taxonomy per tool | Established in parser specs | No data lost without explicit documentation |
| Ad-hoc schema growth | >30% threshold for promotion | Established in design principles | Data-driven schema evolution |

**SpecKit structure update (2025-2026):** The `github/spec-kit` repo now stores constitution in `.specify/memory/constitution.md` (not `.specify/constitution.md` as documented in `docs/parser-speckit.md`). The parser spec may need updating in Phase 4, but for Phase 1 manual translation this doesn't affect the IR schema -- constitution content maps the same way regardless of file path.

## Open Questions

1. **SpecKit real spec availability**
   - What we know: No SpecKit `.specify/` directories exist locally. The `github/spec-kit` repo has templates but limited real-world populated specs.
   - What's unclear: Whether enough real SpecKit specs can be sourced from open source to meet the D-11 requirement of ~5 SpecKit specs.
   - Recommendation: Source 2-3 real SpecKit specs from GitHub (search for repos with `.specify/specification.md`). If insufficient, create 2-3 realistic SpecKit specs from real project descriptions, treating them as "synthetic-realistic" rather than pure edge case synthetics. Adjust the 7 real / 3 synthetic split to 5 real / 5 synthetic if needed, maintaining the even GSD/SpecKit split.

2. **Constitution node schema details**
   - What we know: `type: spec | constitution` is decided (D-13). `governed_by` is an edge type. SpecKit constitution maps to principles.
   - What's unclear: What specific fields does a constitution node have beyond `principles[]`? Is it the same schema as a spec node with different required fields, or a different shape entirely?
   - Recommendation: The existing `docs/ir-schema.md` doesn't define constitution-specific fields. During schema refinement, define a minimal constitution shape: `id`, `title`, `type: constitution`, `principles: [{text, category}]`, `schema_version`, `source_tool`, `source_file`. Keep it minimal -- PITFALLS.md #6 warns about complexity explosion.

3. **`type` field not in current schema**
   - What we know: `docs/ir-schema.md` currently does not include a `type` field. SCHM-05 requires it. The architecture doc (`ARCHITECTURE.md`) mentions it.
   - What's unclear: Whether `type` should be added during schema refinement or was intentionally omitted.
   - Recommendation: Add `type: enum [spec, constitution]` to the schema during Phase 1 refinement. This is explicitly required by SCHM-05 and D-13.

4. **`governed_by` field not in current schema**
   - What we know: The `governed_by` relationship edge is required by SCHM-05 but not present in `docs/ir-schema.md` edge types or field definitions.
   - What's unclear: Same as above.
   - Recommendation: Add `governed_by: list[string]` to the relationships section and `governed-by` to the edge types table during Phase 1 schema refinement.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3 | Validation script | Yes | 3.13.11 | -- |
| PyYAML | YAML frontmatter parsing | Yes | 6.0.3 | -- |
| pytest | Validation script tests | Yes | 9.0.2 | -- |
| python-frontmatter | Not required Phase 1 | No | -- | PyYAML + regex (sufficient) |
| git | Version tracking, spec sourcing | Yes | (system) | -- |

**Missing dependencies with no fallback:** None.

**Missing dependencies with fallback:**
- `python-frontmatter` is not installed but is not needed for Phase 1. PyYAML + regex handles frontmatter parsing.

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.2 |
| Config file | none -- see Wave 0 |
| Quick run command | `pytest tests/test_validate_coverage.py -x` |
| Full suite command | `pytest tests/ -x` |

### Phase Requirements to Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| SCHM-01 | Schema defines typed fields with required/optional/recommended | unit | `pytest tests/test_schema_fields.py -x` | Wave 0 |
| SCHM-05 | Constitution node type with governed_by relationship | unit | `pytest tests/test_schema_fields.py::test_constitution_type -x` | Wave 0 |
| SCHM-06 | Extension fields flagged at >30% threshold | unit | `pytest tests/test_validate_coverage.py::test_extension_threshold -x` | Wave 0 |
| VALD-02 | Validation reports field coverage | unit | `pytest tests/test_validate_coverage.py::test_coverage_report -x` | Wave 0 |
| VALD-03 | Extension threshold detection | unit | `pytest tests/test_validate_coverage.py::test_extension_threshold -x` | Wave 0 |
| VALD-04 | Constitution fidelity comparison | unit | `pytest tests/test_validate_coverage.py::test_constitution_observations -x` | Wave 0 |
| VALD-05 | Gate 1: 10 specs, zero new fields in final 3 | manual | Review `test-specs/reports/gate1-log.md` | N/A (manual process) |

### Sampling Rate
- **Per task commit:** `pytest tests/ -x`
- **Per wave merge:** `pytest tests/ -x`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_validate_coverage.py` -- covers VALD-02, VALD-03, VALD-04
- [ ] `tests/test_schema_fields.py` -- covers SCHM-01, SCHM-05, SCHM-06
- [ ] `tests/conftest.py` -- shared fixtures (sample IR documents, extension-heavy specs)
- [ ] `pytest.ini` or `pyproject.toml` [tool.pytest.ini_options] -- test config

## Sources

### Primary (HIGH confidence)
- `docs/ir-schema.md` -- current schema draft, field definitions, loss surface tables
- `docs/parser-gsd.md` -- GSD field mapping table, warning taxonomy (8 types)
- `docs/parser-speckit.md` -- SpecKit field mapping table, constitution handling, warning taxonomy (9 types)
- `docs/emitters.md` -- emitter contracts, round-trip expectations
- `docs/validation-protocol.md` -- Gate 1/2/3 process, pass criteria, anti-patterns
- `.planning/research/PITFALLS.md` -- risk-ranked pitfalls, especially #1, #2, #6
- `.planning/research/ARCHITECTURE.md` -- component boundaries, build order

### Secondary (MEDIUM confidence)
- [github/spec-kit](https://github.com/github/spec-kit) -- SpecKit directory structure and constitution format verified via repo
- [gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done) -- GSD framework structure confirmed

### Tertiary (LOW confidence)
- SpecKit `.specify/memory/constitution.md` path change (observed in web search, needs verification against actual repo files for Phase 4)

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- all dependencies are stdlib or already installed, no external packages needed
- Architecture: HIGH -- file structure is simple (scripts + test-specs + tests), no package scaffolding
- Pitfalls: HIGH -- documented in project's own PITFALLS.md, directly applicable to Phase 1
- Test spec sourcing: MEDIUM -- GSD specs available locally, SpecKit specs may need creative sourcing
- Constitution node design: MEDIUM -- clear what to include in schema, unclear on exact field shape

**Research date:** 2026-03-27
**Valid until:** 2026-04-27 (schema design is stable domain, no fast-moving dependencies)
