# IronSpec

## What This Is

A canonical intermediate representation (IR) for spec-driven development artifacts.
IronSpec defines a common schema that tools like GSD, SpecKit, BMAD, and OpenSpec
map to and from, making specs portable across tools and teams. Every translation
loss is explicit. The IR files as DAG nodes in an Obsidian vault. A Claude Code
skill provides the execution layer.

## Core Value

Same-tool round-trip fidelity: `toolA -> IR -> toolA` must be lossless. Cross-tool
translation has known, documented loss. No silent drops, ever.

## Requirements

### Validated

- [x] Canonical IR schema with every field justified by real spec data — Validated in Phase 1
- [x] Validation script that reports field coverage, loss, and extension usage against real specs — Validated in Phase 1
- [x] Constitution modeled as separate IR node type with `governed_by` relationship — Validated in Phase 1, kept per Phase 2 verdict
- [x] Python package (`ironspec`) installable via `pip install -e .` — Validated in Phase 2
- [x] Pydantic models enforce field types, enums, required fields, and cross-field rules — Validated in Phase 2
- [x] `ironspec validate` CLI command with exit codes 0/1/2 — Validated in Phase 2
- [x] Frontmatter round-trip preserves all fields exactly — Validated in Phase 2

### Active

- [ ] Same-tool round-trip lossless (`GSD -> IR -> GSD`, `SpecKit -> IR -> SpecKit`)
- [ ] All losses produce explicit `parse_warnings` or `emit_warnings`
- [ ] `extensions` field used only with written justification; fields appearing in >30% of specs promoted to core
- [ ] GSD parser/emitter with zero silent loss on 5 real specs
- [x] SpecKit parser/emitter with zero silent loss on 5 real specs -- Validated in Phase 4
- [x] Obsidian vault DAG wiring with raw import nodes, IR nodes, and constitution nodes -- Validated in Phase 5
- [x] 25+ Dataview queries functional against populated vault -- Validated in Phase 5 (30 query contract tests)
- [ ] `spec-translate` Claude Code skill with vault boundary enforcement
- [ ] Gate 3 validation: two consecutive clean batches of 10 stranger specs

### Out of Scope

- BMAD, OpenSpec parsers -- adapters added after v1 stabilizes the IR
- GUI or web interface
- Real-time file watching / daemon mode
- Automatic spec generation from codebases
- Execution layer -- IronSpec describes specs, does not run them
- Schema migration tooling -- re-import from raw import nodes if schema changes

## Context

Spec-driven development tools (GSD, SpecKit, BMAD, OpenSpec) all express the same
underlying concepts differently. Teams adopt one tool and their specs become locked
to that tool's format. IronSpec makes specs portable by defining a canonical common
form that all tools map to and from.

The existing repo has detailed design docs (IR schema, parser specs, emitter specs,
validation protocol), Obsidian templates, Dataview queries, and a Claude Code skill
definition. No Python source code yet. The design work preceded this project
initialization.

Eventually this should be usable outside LLM context as standalone tooling. The
Python package scaffold is the right foundation for that future.

### Design Decisions from Initialization

**IR is the source of truth.** Once a spec is translated to IR, the IR node is
canonical. Raw import nodes preserve the original verbatim for provenance. Extensions
are immutable snapshots from the original parse -- they capture what the source tool
had that IR doesn't model natively. Extensions are from the original source only.

**One IR node per feature.** Each feature/phase in a source spec directory becomes
its own IR node. If a GSD project has 5 phases, that's 5 nodes. If a SpecKit project
has 3 features, that's 3 nodes. The parser detects feature boundaries; it doesn't
force a target count.

**Constitution as a separate node type.** Constitutions are philosophically different
from constraints -- they express principles that guide judgment, not hard rules.
The IR schema adds `type: spec | constitution` and a `governed_by` relationship edge.
SpecKit parser creates constitution nodes from `constitution.md`. GSD parser does NOT
fabricate constitutions from fragments -- the developer adds one after translation.

> **Escape hatch:** If constitution-as-node doesn't survive Phase 1 validation
> (researchers/planners can't reason about the wiring, or it doesn't demonstrably
> improve round-trip fidelity over constraint flattening), drop it and revert to
> constraints-only with documented loss.

**Same-tool round-trip is the litmus test.** `toolA -> IR -> toolA` must be lossless.
This is the governing contract. Cross-tool translation has known loss -- that's
expected and documented. The >30% threshold governs when unmapped fields get promoted
to core schema.

**Some loss is acceptable.** People doing due diligence should review their spec and
discuss with their SDD tool, not just translate and execute immediately. The IR
optimizes for canonical common form, not lossless archive of every tool-specific
detail.

**`extra: {}` requires explicit justification.** The temptation to dump unmapped fields
into extensions erodes the IR's value. Every extension field needs a written
justification. Fields appearing in >30% of translated specs must be promoted to core
or explicitly rejected with rationale.

**Provenance on re-parse: immutable raw imports, supersedes chain.** When a source
spec is modified and re-parsed: raw import is immutable (captured a moment in time),
re-parse creates a new raw import and a new IR node with `supersedes` link to the
original. Old IR node gets `status: deprecated`. Full version history preserved.

### Open Research Questions

**Cross-tool re-import provenance.** When a spec goes `GSD -> IR -> SpecKit -> (edit) -> re-parse`,
the new IR node has no automatic link back to the original GSD-derived IR node.
Existing graph/knowledge management systems may have solved this. Flag for phase
researchers to surface solutions before committing to an approach.

## Constraints

- **Language**: Python 3.11+, no LLM calls in core package -- pure Python only
- **Dependencies**: pydantic, ruamel.yaml, click, pathlib, hashlib
- **Vault**: Obsidian with Dataview plugin, vault boundary enforcement via `assert_vault_access`
- **Skill**: Claude Code skill integrates with Project Firebird session model
- **Test data**: Mix of real GSD/SpecKit specs and synthetic fixtures for edge cases

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| IR as source of truth, extensions immutable from original source | Prevents extension accretion across tool chains, keeps provenance clean | -- Pending |
| One IR node per feature, not per project | Preserves feature boundaries for queryability and cross-tool translation | -- Pending |
| Constitution as separate node type with `governed_by` edge | Avoids category error of flattening principles into constraints | -- Pending |
| Same-tool round-trip lossless as governing contract | Makes fidelity testable and concrete, cross-tool loss is documented and expected | -- Pending |
| >30% threshold for extension-to-core promotion | Prevents premature schema expansion while ensuring real patterns get captured | -- Pending |
| Immutable raw imports with supersedes chain on re-parse | Preserves full version history without mutating existing nodes | -- Pending |
| Phase 1 validation script tests schema coverage, not parser correctness | Ensures schema is right before building parsers against it | -- Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `/gsd:transition`):
1. Requirements invalidated? -> Move to Out of Scope with reason
2. Requirements validated? -> Move to Validated with phase reference
3. New requirements emerged? -> Add to Active
4. Decisions to log? -> Add to Key Decisions
5. "What This Is" still accurate? -> Update if drifted

**After each milestone** (via `/gsd:complete-milestone`):
1. Full review of all sections
2. Core Value check -- still the right priority?
3. Audit Out of Scope -- reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-04-18 after Phase 4 completion*
