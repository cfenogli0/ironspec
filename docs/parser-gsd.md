# IronSpec — GSD Parser Spec

## Input Structure

GSD projects produce the following files relevant to parsing:

```
.planning/
├── ROADMAP.md          ← milestone/phase structure, project goal
└── phases/
    └── <phase-N>/
        ├── PLAN.md     ← slice/task breakdown, acceptance, constraints
        └── discuss/    ← locked product decisions (optional)
            └── *.md
```

Parser operates at two levels:
- **Project level**: ROADMAP.md → one IR node per phase
- **Slice level**: PLAN.md → one IR node per slice (finer granularity)

Default: phase-level parsing. Slice-level via `--granularity=slice` flag.

---

## Detection Heuristics

A directory is a GSD project if:
1. `.planning/ROADMAP.md` exists, AND
2. `.planning/phases/` directory exists, AND
3. At least one `PLAN.md` exists under phases/

Confidence: high if all three present, low if only ROADMAP.md present.

---

## Field Mapping — Phase Level

One IR node per phase in ROADMAP.md.

| IR Field | GSD Source | Method | Confidence |
|---|---|---|---|
| `id` | phase directory name | slugify + sequence | high |
| `title` | phase heading in ROADMAP | regex h3 extraction | high |
| `version` | git tag or date | git log or file mtime | medium |
| `schema_version` | n/a | injected by parser | n/a |
| `goal` | phase description paragraph | first non-heading paragraph | medium |
| `context` | project preamble in ROADMAP | content before first h2 | medium |
| `acceptance_criteria` | phase success criteria section | regex "Acceptance:" block | high |
| `in_scope` | not in GSD | n/a | n/a → warn |
| `out_of_scope` | "Out of Scope" section if present | regex | low |
| `constraints` | discuss phase decisions | full text extraction | low |
| `depends_on` | phase sequence implied | phase N depends on N-1 | medium |
| `related` | not in GSD | n/a | n/a |
| `derived_from` | set to raw import node ID | injected | n/a |
| `status` | ROADMAP status markers | regex ✅ / 🔄 / ⬜ | medium |
| `source_tool` | `gsd` | hardcoded | n/a |
| `source_file` | relative path to ROADMAP.md | injected | n/a |
| `author` | git log first commit | git log | low |

### Known Losses at Phase Level

- Wave/parallel execution structure → `extensions.gsd.waves`
- Model profile assignments → `extensions.gsd.model_profile`
- Auto mode flag → `extensions.gsd.auto_mode`
- Discuss phase Q&A format → flattened into `constraints`, warn generated
- Individual task granularity → acceptance criteria only captures phase-level

---

## Field Mapping — Slice Level

One IR node per PLAN.md slice.

| IR Field | GSD Source | Method | Confidence |
|---|---|---|---|
| `id` | phase + slice number | composite slug | high |
| `title` | PLAN.md title heading | h1 extraction | high |
| `goal` | "Goal:" or "Objective:" section | regex | medium |
| `acceptance_criteria` | "Must be TRUE" / checklist items | regex checklist | high |
| `out_of_scope` | explicit exclusion lines | regex "Not:" / "Exclude:" | low |
| `constraints` | constraint blocks | regex | medium |
| `depends_on` | previous slice ID | sequential inference | medium |
| `status` | commit existence for slice | git log check | medium |

---

## Raw Import Node

Before creating the IR node, parser creates a raw import node:

```yaml
---
id: raw-gsd-<repo-slug>-<timestamp>
type: external-spec
source_tool: gsd
source_file: <relative path>
imported_at: <ISO 8601>
format_version: <GSD version if detectable>
checksum: <sha256 of source file>
tags: [raw-import, gsd]
---

Raw content or summary of source file preserved here.
```

The IR node then sets `derived_from: raw-gsd-<repo-slug>-<timestamp>`.

Drift detection: if source file checksum differs from checksum stored in
raw import node, emit `parse_warnings` entry with severity: warn, message:
"Source file has changed since import. Re-parse recommended."

---

## Warning Taxonomy for GSD Parser

| Warning | Field | Severity | Trigger |
|---|---|---|---|
| `gsd.no_acceptance_block` | acceptance_criteria | error | ROADMAP phase has no "Acceptance:" section |
| `gsd.discuss_phase_flattened` | constraints | warn | discuss/ directory exists and was read |
| `gsd.goal_inferred` | goal | warn | goal extracted from description, no explicit "Goal:" marker |
| `gsd.wave_structure_lost` | extensions | info | PLAN.md contains wave annotations |
| `gsd.model_profile_lost` | extensions | info | model profile found in GSD settings |
| `gsd.status_unknown` | status | warn | no status marker found, defaulting to draft |
| `gsd.out_of_scope_missing` | out_of_scope | info | no explicit out-of-scope section found |
| `gsd.source_drift` | derived_from | warn | source file changed since import |

---

## Test Cases

### TC-GSD-001: Minimal valid ROADMAP

Input: ROADMAP.md with one phase, explicit Acceptance: block, no discuss/
Expected: IR node created, zero warnings except gsd.out_of_scope_missing (info)

### TC-GSD-002: ROADMAP with discuss phase

Input: ROADMAP.md + discuss/decisions.md
Expected: IR node created, constraints populated from discuss,
gsd.discuss_phase_flattened warn generated

### TC-GSD-003: Multi-phase ROADMAP

Input: ROADMAP.md with 4 phases
Expected: 4 IR nodes, depends_on chain [phase-2 depends on phase-1, etc.]
Raw import node shared, all IR nodes derived_from same raw node.

### TC-GSD-004: ROADMAP missing Acceptance blocks

Input: ROADMAP.md phase with no Acceptance: section
Expected: IR node created, acceptance_criteria empty,
gsd.no_acceptance_block error generated

### TC-GSD-005: ROADMAP with status markers

Input: ✅ Phase 1, 🔄 Phase 2, ⬜ Phase 3
Expected: status: done, in_progress, draft respectively

### TC-GSD-006: Slice-level parsing

Input: PLAN.md with 3 tasks, wave annotations
Expected: 3 IR nodes, gsd.wave_structure_lost info on each,
wave data preserved in extensions.gsd.waves

### TC-GSD-007: Source drift

Input: Raw import node with checksum X, source file now has checksum Y
Expected: gsd.source_drift warn on re-parse

### TC-GSD-008: Stranger spec

Input: GSD ROADMAP not written by IronSpec team
Expected: no crash, all unrecognized fields → extensions or warnings

---

## Parser Implementation Notes

```python
# Entry point signature
def parse_gsd(
    project_root: Path,
    granularity: Literal["phase", "slice"] = "phase",
    vault_path: Path | None = None,
) -> list[IRDocument]:
    ...

# IRDocument is a dataclass matching the IR schema
# Returns list because one GSD project → multiple IR nodes
# vault_path: if provided, writes raw import node to vault
```

Dependency: `python-frontmatter`, `pyyaml`, `pathlib`, `hashlib`
No LLM calls in the parser. Pure structural extraction.
Sonnet is called by the skill layer for ambiguous field resolution,
not by the parser itself.
