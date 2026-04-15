# Research Summary — IronSpec

## Stack

Python 3.11+ with pydantic 2.x for IR model + validation, python-frontmatter for YAML frontmatter I/O, click for CLI. Six runtime dependencies total. pytest + syrupy + deepdiff for round-trip fidelity testing. No graph library needed for v1 — Obsidian vault IS the graph database, Dataview handles traversal.

Key stack decision: pydantic over raw dataclasses. Pydantic gives schema validation, serialization, JSON Schema export, and cross-field validators — all critical for an IR where "every field must be justified."

## Table Stakes Features

1. Schema validation (field-level + cross-field + schema version)
2. Parsers with feature boundary detection and warning generation
3. Emitters with provenance footer and read-only IR contract
4. Same-tool round-trip lossless fidelity
5. Structured warning system (error/warn/info, no silent drops)
6. Raw import nodes with checksums for provenance

## Architecture

Four layers with strict boundaries:
- **Skill layer** (LLM-assisted) → **CLI layer** (human-facing) → **Core library** (pure Python) → **Storage layer** (Obsidian vault)

Key rule: No LLM calls below the skill layer. Everything in core is deterministic and testable.

Parser/emitter plugin architecture: BaseParser/BaseEmitter ABCs, auto-detection via confidence scores, tool-specific modules. Adding BMAD later means one new file + registration.

## Critical Risks (Top 3)

1. **Constitution node complexity** — highest-risk design decision. One-to-many governance wiring touches every layer. Escape hatch: drop if Phase 1 shows no fidelity improvement over constraint flattening.

2. **Extensions bag anti-pattern** — structural incentive to dump unmapped fields into extensions. Mitigation: >30% threshold, written justification, validation script audit.

3. **Kitchen-sink schema** — pressure to add fields for every tool's idiosyncrasies. Mitigation: Gate 1 on 10 real specs, field justification requirement.

## Open Research Questions

- **Cross-tool provenance:** W3C PROV-DM (Entity/Activity/Agent model) may offer a cleaner pattern than ad-hoc supersedes chains for `Tool A → IR → Tool B → edit → re-import` lineage. Flag for Phase 1 research.

- **Markdown parsing approach:** Pure regex vs markdown AST parser (mistune/markdown-it-py) for structural extraction. Regex is simpler but brittle. AST is more robust but heavier. Decision point in Phase 2/3.

## Build Order Implications

Dependencies dictate:
1. IR Model + Validation → everything depends on this
2. Validation Script → proves schema before parsers
3. Raw Import + Provenance → parsers need these
4. GSD Parser/Emitter and SpecKit Parser/Emitter (can parallelize)
5. Vault Writer + DAG Wiring → needs working parsers
6. CLI Layer → orchestrates core
7. Skill Layer → wraps CLI with LLM assistance

This maps cleanly to the 4-milestone structure. Milestones 1-2 are the load-bearing work. Milestones 3-4 are integration and validation.
