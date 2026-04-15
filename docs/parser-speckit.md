# IronSpec — SpecKit Parser Spec

## Input Structure

SpecKit projects produce the following files:

```
.specify/
├── constitution.md      ← non-negotiable project principles
├── specification.md     ← what to build, user stories, acceptance criteria
├── technical-plan.md   ← stack, architecture, constraints
└── tasks.md            ← ordered task breakdown
```

Parser reads all four files. Creates one IR node per specification.md feature
section. Constitution maps to constraints across all IR nodes from that project.

---

## Detection Heuristics

A directory is a SpecKit project if:
1. `.specify/` directory exists, AND
2. `specification.md` exists inside it

Confidence: high if all four files present.
Low confidence (warn): if only specification.md present.

---

## Field Mapping

One IR node per feature in specification.md.

| IR Field | SpecKit Source | Method | Confidence |
|---|---|---|---|
| `id` | feature number from spec | `## Feature N:` extraction | high |
| `title` | feature heading | h2 text after "Feature N:" | high |
| `version` | git tag or file mtime | git log | medium |
| `schema_version` | n/a | injected | n/a |
| `goal` | feature description first paragraph | paragraph extraction | high |
| `context` | feature background section | "Background:" or "Why:" block | medium |
| `acceptance_criteria` | acceptance criteria section | checklist extraction | high |
| `in_scope` | "In Scope:" section | regex | medium |
| `out_of_scope` | "Out of Scope:" section | regex | high |
| `constraints` | constitution.md principles + technical-plan.md stack | full extraction | medium |
| `depends_on` | task dependency markers | `depends_on:` frontmatter in tasks | medium |
| `related` | "Related:" sections | regex | low |
| `derived_from` | raw import node ID | injected | n/a |
| `status` | task completion state | tasks.md checklist ratio | low |
| `source_tool` | `speckit` | hardcoded | n/a |
| `author` | git log | git log | low |

---

## Constitution Handling

The constitution.md is NOT an IR node. It maps to `constraints` across
all IR nodes parsed from that project.

```
constitution.md principles
      │
      ▼
constraints[] on every IR node from this project
      +
parse_warnings[]: "constraints populated from SpecKit constitution —
                   constitution is richer than constraints field captures"
```

If constitution has sections (Library-First, TDD, etc.), each section
maps to one constraint string. Section heading becomes prefix:
`"Library-First: features must begin as standalone libraries"`

---

## Raw Import Node

One raw import node per SpecKit project (not per feature).
References all four source files.

```yaml
---
id: raw-speckit-<repo-slug>-<timestamp>
type: external-spec
source_tool: speckit
source_files:
  - .specify/constitution.md
  - .specify/specification.md
  - .specify/technical-plan.md
  - .specify/tasks.md
imported_at: <ISO 8601>
checksums:
  constitution: <sha256>
  specification: <sha256>
  technical-plan: <sha256>
  tasks: <sha256>
tags: [raw-import, speckit]
---
```

Multiple source files means drift detection checks each checksum independently.
A changed tasks.md (common) does not invalidate the specification IR node
unless specification.md also changed.

---

## Warning Taxonomy for SpecKit Parser

| Warning | Field | Severity | Trigger |
|---|---|---|---|
| `speckit.constitution_flattened` | constraints | warn | constitution.md exists and was read |
| `speckit.no_technical_plan` | constraints | warn | technical-plan.md missing |
| `speckit.user_stories_flattened` | acceptance_criteria | info | user story format detected, flattened |
| `speckit.tasks_not_mapped` | acceptance_criteria | info | tasks.md exists but not mapped to criteria |
| `speckit.clarify_answers_lost` | context | warn | clarify Q&A section detected |
| `speckit.status_inferred` | status | warn | status derived from task completion %, not explicit |
| `speckit.no_acceptance_criteria` | acceptance_criteria | error | no checklist found in specification.md |
| `speckit.constitution_missing` | constraints | info | no constitution.md found |
| `speckit.source_drift` | derived_from | warn | any source file checksum changed |

---

## Test Cases

### TC-SK-001: Full project (all four files)

Input: constitution + specification + plan + tasks
Expected: IR node per feature, constraints from constitution,
speckit.constitution_flattened warn on each node

### TC-SK-002: Specification only (no constitution)

Input: specification.md only
Expected: IR nodes created, constraints empty,
speckit.constitution_missing info generated

### TC-SK-003: Multi-feature specification

Input: specification.md with 3 features
Expected: 3 IR nodes, one shared raw import node,
all three derived_from same raw node

### TC-SK-004: Feature with explicit out_of_scope

Input: Feature section with "Out of Scope:" block
Expected: out_of_scope populated, zero loss on this field

### TC-SK-005: Feature with user story format

Input: "As a user, I want to..." format
Expected: acceptance_criteria populated from stories,
speckit.user_stories_flattened info generated

### TC-SK-006: Incomplete tasks.md

Input: tasks.md with 3/5 tasks checked
Expected: status: in_progress (60% complete threshold),
speckit.status_inferred warn generated

### TC-SK-007: Constitution with numbered principles

Input: 1. Library-First... 2. TDD... 3. No external deps...
Expected: constraints[] has 3 entries, one per principle

### TC-SK-008: Missing specification.md

Input: .specify/ directory exists but no specification.md
Expected: parser returns empty list, logs detection failure, no crash

---

## Parser Implementation Notes

```python
# Entry point signature
def parse_speckit(
    project_root: Path,
    vault_path: Path | None = None,
) -> list[IRDocument]:
    ...

# Returns list — one IR node per feature in specification.md
# Constitution applied to all returned nodes
```

One key difference from GSD parser: SpecKit parser must correlate
tasks.md entries back to specification.md features to populate
`acceptance_criteria[].verifiable` accurately. This correlation is
heuristic (feature number matching) and will generate warnings when
the correlation is ambiguous.
