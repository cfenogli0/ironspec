# IronSpec — Canonical IR Schema

Version: 0.1.0
Status: draft — stabilize via Gate 1/2/3 before cutting 1.0.0

---

## Design Principles

1. Minimum viable fields. Every field must be justified by real data.
2. No tool-specific concepts in core. Tool idioms live in extensions or warnings.
3. All losses are explicit. Nothing drops silently.
4. Human-readable first. Machine-parseable second.
5. Frontmatter is metadata. Body is content. Never mix them.

---

## Schema Definition

```yaml
# ── IDENTITY ──────────────────────────────────────────────────────────────────

id: string
# Stable, unique, human-readable identifier.
# Format: <type>-<slug>-<sequence> e.g. feat-auth-001
# Never changes after creation. Use supersedes for replacements.
# Required.

title: string
# Short label. One line. No punctuation at end.
# Required.

version: string
# Semver preferred. Date-based acceptable: YYYY-MM-DD.
# Increment on any structural change to goal or acceptance_criteria.
# Required.

schema_version: string
# IronSpec schema version this document was written against.
# Always set by parser/emitter. Do not set manually.
# Required.

type: enum
# spec | constitution
# "spec" for feature/requirement specifications.
# "constitution" for governance/principles documents.
# Required.

# ── INTENT ────────────────────────────────────────────────────────────────────

goal: string
# Single statement of what must be true when this spec is done.
# Write in present tense as if already complete.
# "Users can authenticate with email and password."
# Not a task. Not a how. The observable end state.
# Required.

context: string
# Why this exists. What problem it solves. What breaks without it.
# 2-4 sentences max. If you need more, the goal is too broad.
# Optional but strongly recommended.

# ── ACCEPTANCE ────────────────────────────────────────────────────────────────

acceptance_criteria:
  - description: string
    # What must be observable or measurable.
    verifiable: bool
    # true = can be checked by a machine or a human following a procedure.
    # false = requires judgment. Flag these for manual review.
    verification_method: string
    # Optional. "unit test", "integration test", "manual QA", "code review"

# At least one criterion required.
# Each criterion must be independently checkable.
# If a criterion requires another to be true first, split them.

# ── SCOPE ─────────────────────────────────────────────────────────────────────

in_scope:
  - string
# Explicit list of what this spec covers.
# Optional but recommended for specs with fuzzy boundaries.

out_of_scope:
  - string
# Explicit list of what this spec does NOT cover.
# This is load-bearing. Prevents scope creep during implementation.
# Optional but strongly recommended.

constraints:
  - string
# Non-negotiables. Tech stack, patterns, compliance, architectural rules.
# "Must use existing users table."
# "Must not introduce new external dependencies."
# Optional.

# ── RELATIONSHIPS ─────────────────────────────────────────────────────────────

depends_on:
  - string
# IDs of specs that must be complete before this one can start.
# Hard dependency. DAG edge type: depends-on.
# Optional.

related:
  - string
# IDs of specs that are informational neighbors.
# Soft reference. DAG edge type: related.
# Does not affect build order.
# Optional.

derived_from: string
# ID of the raw import node this IR document was parsed from.
# Set by parser. Never set manually.
# DAG edge type: derived-from.
# Required on all parsed documents. Null on native IR documents.

supersedes: string
# ID of the spec this document replaces.
# DAG edge type: supersedes.
# The superseded spec should be set to status: deprecated.
# Optional.

governed_by:
  - string
# IDs of constitution nodes whose principles govern this spec.
# DAG edge type: governed-by.
# Optional.

# ── STATE ─────────────────────────────────────────────────────────────────────

status: enum
# draft       — being written, not ready for implementation
# ready       — acceptance criteria complete, dependencies met, ready to build
# in_progress — actively being implemented
# blocked     — cannot proceed, see blocked_by
# done        — all acceptance criteria verified
# deprecated  — superseded or abandoned, retained for provenance
# Required.

blocked_by: string
# Free text. Describe what is blocking. Not an ID reference.
# Required when status: blocked. Ignored otherwise.

# ── PROVENANCE ────────────────────────────────────────────────────────────────

source_tool: enum
# gsd | speckit | bmad | openspec | native | unknown
# Set by parser. "native" for docs written directly in IR format.
# Required.

source_file: string
# Relative path to the source file within the repo or working directory.
# Set by parser.
# Required on parsed documents.

imported_at: datetime
# ISO 8601. Set by parser at import time.
# Required on parsed documents.

last_validated: datetime
# ISO 8601. Set by validation skill on last successful Gate 2 round-trip.
# Optional.

author: string
# Optional. Free text. Not enforced.

# ── EMIT TARGETS ──────────────────────────────────────────────────────────────

emit_targets:
  - tool: enum
    # gsd | speckit | bmad | openspec
    emitted_at: datetime
    emitted_file: string

# Populated by emitter. Tracks where this IR has been exported.
# Optional.

# ── WARNINGS ──────────────────────────────────────────────────────────────────

parse_warnings:
  - field: string
    # Which IR field was affected.
    severity: enum
    # info | warn | error
    # error = this field is required and could not be populated.
    # warn  = this field was populated but with low confidence.
    # info  = this field was not in the source; defaulted or skipped.
    message: string
    source_excerpt: string
    # Optional. The raw text from the source that caused the warning.

emit_warnings:
  - field: string
    severity: enum
    message: string

# Empty arrays are valid. Omit entirely if no warnings.
# parse_warnings are written by parsers. Never edited manually.
# emit_warnings are written by emitters. Never edited manually.

# ── EXTENSIONS ────────────────────────────────────────────────────────────────

extensions:
  tool: string
  # Which tool this extension block came from.
  data: {}
  # Freeform. Unstructured tool-specific data that has no IR equivalent.
  # If the same extension field appears in >30% of imports, promote to core.

# Extensions are the holding pen, not the destination.
# Review extensions at each schema version bump.
```

---

## Field Status Reference

| Field | Required | Set By | Notes |
|---|---|---|---|
| id | yes | author / parser | never changes |
| title | yes | author / parser | |
| version | yes | author / parser | |
| schema_version | yes | parser / emitter | |
| type | yes | author / parser | spec or constitution |
| goal | yes | author / parser | single statement |
| context | recommended | author / parser | |
| acceptance_criteria | yes (1+) | author / parser | |
| in_scope | recommended | author / parser | |
| out_of_scope | recommended | author / parser | |
| constraints | recommended | author / parser | |
| depends_on | if applicable | author / parser | |
| related | optional | author / parser | |
| derived_from | yes (parsed) | parser | null on native |
| supersedes | if applicable | author | |
| governed_by | optional | author / parser | constitution IDs |
| status | yes | author / parser | |
| blocked_by | if blocked | author | |
| source_tool | yes | parser | |
| source_file | yes (parsed) | parser | |
| imported_at | yes (parsed) | parser | |
| last_validated | optional | validator | |
| author | optional | author | |
| emit_targets | optional | emitter | |
| parse_warnings | if any | parser | |
| emit_warnings | if any | emitter | |
| extensions | if needed | parser | review periodically |

---

## Known Loss Surface by Tool

### GSD → IR

| GSD Concept | IR Mapping | Loss? |
|---|---|---|
| ROADMAP goal | `goal` | None |
| Phase description | `goal` + `context` | Partial — phases collapse to one IR node per phase |
| Slice breakdown | `acceptance_criteria` | Partial — wave/parallel structure lost |
| PLAN.md tasks | `acceptance_criteria` | Partial — task granularity flattened |
| Wave execution order | `extensions.gsd.waves` | Yes — no IR equivalent |
| Discuss phase decisions | `constraints` + `context` | Partial — freeform, low confidence |
| Model profile assignments | `extensions.gsd.model_profile` | Yes — no IR equivalent |
| Auto mode flag | `extensions.gsd.auto_mode` | Yes — execution concern, not spec concern |

### SpecKit → IR

| SpecKit Concept | IR Mapping | Loss? |
|---|---|---|
| Constitution principles | `constraints` | Partial — constitution is richer than constraints |
| Specification goal | `goal` | None |
| User stories | `acceptance_criteria` | Partial — user story format flattened |
| Technical plan stack | `constraints` | Partial — architecture details partially captured |
| Technical plan rationale | `context` | Partial |
| Task list | `acceptance_criteria` | Partial — tasks are more granular |
| Checkpoint validation | `acceptance_criteria[].verifiable` | Partial |
| /speckit.clarify answers | `context` | Partial — Q&A format lost |

---

## Edge Types

| Type | Direction | Meaning |
|---|---|---|
| `depends-on` | this → target | this cannot start until target is done |
| `derived-from` | this → source | this was parsed from source |
| `related` | this ↔ target | informational neighbor |
| `supersedes` | this → old | this replaces old |
| `governed-by` | this → constitution | this spec is governed by constitution's principles |

In Obsidian: all edges are wikilinks. Edge type is encoded in frontmatter
relationship arrays, not in the wikilink itself.

---

## Versioning Policy

- Patch (0.0.x): documentation fixes, no field changes
- Minor (0.x.0): new optional fields, no breaking changes
- Major (x.0.0): field renames, type changes, required field additions

All parsed documents carry `schema_version`. Validator rejects documents
written against a schema more than one major version behind current.
