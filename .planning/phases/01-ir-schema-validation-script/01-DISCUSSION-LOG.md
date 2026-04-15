# Phase 1: IR Schema & Validation Script - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-03-27
**Phase:** 01-ir-schema-validation-script
**Areas discussed:** Schema format, Validation script, Test spec sourcing, Constitution verdict

---

## Schema Format

### IR Documents — Schema Definition Approach

| Option | Description | Selected |
|--------|-------------|----------|
| Pydantic IS the schema | Single source of truth in code. docs/ir-schema.md stays as human docs. | |
| JSON Schema export | Auto-generate from pydantic. Nearly free, supports future standalone use. | ✓ |
| You decide | Claude's discretion | |

**User's choice:** JSON Schema export
**Notes:** Pros/cons analysis presented. User chose JSON Schema for future standalone-outside-LLM support. Noted this is a Phase 2 deliverable, not Phase 1.

### IR Documents — Document Format

| Option | Description | Selected |
|--------|-------------|----------|
| Frontmatter + body | Obsidian-native. Human-readable. Aligns with vault-as-knowledge-layer. | ✓ |
| Pure YAML | Simpler parsing. Everything structured. Doesn't render well in Obsidian. | |
| You decide | Claude's discretion | |

**User's choice:** Frontmatter + body
**Notes:** Pros/cons analysis presented. Clear alignment with vault design.

---

## Validation Script

### Input Mode

| Option | Description | Selected |
|--------|-------------|----------|
| Single spec path | One at a time, simple | |
| Batch directory | Auto-detect all specs in directory | |
| Both | Single default, --batch for directory | ✓ |

**User's choice:** Both

### Output Format

| Option | Description | Selected |
|--------|-------------|----------|
| Terminal table | Human-readable stdout | |
| Markdown report | Full .md coverage analysis | |
| Both | Terminal summary, --report for markdown | ✓ |

**User's choice:** Both

### Script Type

| Option | Description | Selected |
|--------|-------------|----------|
| Standalone script | Simple .py, no package install | ✓ |
| Early CLI subcommand | Build minimal package in Phase 1 | |

**User's choice:** Standalone script

---

## Test Spec Sourcing

### Source

| Option | Description | Selected |
|--------|-------------|----------|
| My repos only | Personal GSD/SpecKit projects | |
| My repos + open source | Personal + GitHub projects | ✓ |
| Let me explain | Different strategy | |

**User's choice:** My repos + open source

### Ratio

| Option | Description | Selected |
|--------|-------------|----------|
| 7 real / 3 synthetic | Mostly real, synthetics for edge cases | ✓ |
| 5 real / 5 synthetic | Even split | |
| All 10 real | No synthetics | |

**User's choice:** 7 real / 3 synthetic

### Tool Mix

| Option | Description | Selected |
|--------|-------------|----------|
| Mostly GSD | Heavier representation for primary tool | |
| Even split | ~5 GSD / ~5 SpecKit | ✓ |
| You decide | Claude's discretion | |

**User's choice:** Even split

---

## Constitution Verdict

### Fidelity Bar

| Option | Description | Selected |
|--------|-------------|----------|
| Round-trip comparison | Better data preservation = keep | |
| Queryability test | Enables queries flat constraints can't = keep | |
| Both | Must pass both fidelity AND queryability | ✓ |

**User's choice:** Both (but then deferred — see below)

### Kill Decision Deferral

User requested deferring the keep/kill decision to Phase 2. Rationale: Phase 1 lacks the tooling (pydantic models, validation CLI) to make a rigorous data-driven comparison. Phase 1 gathers data; Phase 2 makes the call with real tooling.

**Kill criteria (Phase 2):**
- No measurable round-trip fidelity gain with real tooling on 3+ SpecKit specs
- `governed_by` wiring creates problems the pydantic model can't express cleanly

---

## Claude's Discretion

- Terminal table formatting for validation script
- Specific open source repos for test specs
- Synthetic spec edge case design
- Markdown report structure

## Deferred Ideas

- JSON Schema export — Phase 2
- Constitution verdict — Phase 2 gate
- Cross-tool provenance research — Phase 3
- Markdown AST vs regex — Phase 2/3
