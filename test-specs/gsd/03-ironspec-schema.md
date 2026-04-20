---
id: gsd-ironspec-schema-001
title: IronSpec IR Schema and Validation Script
version: "0.1.0"
schema_version: "0.1.0"
type: spec
goal: Schema is stable enough that manual translation of 10 real specs introduces no new field categories in the final 3
context: >-
  IronSpec defines a canonical intermediate representation for spec-driven
  development artifacts. Phase 1 stabilizes the IR schema against real spec data
  through iterative manual translation and builds a validation script that
  reports field coverage and extension thresholds. The schema includes
  constitution-as-node support (type field, governed_by edge) with data
  gathering for a Phase 2 keep/kill decision.
acceptance_criteria:
  - description: >-
      IR schema defines every field with type and required/optional/recommended
      status, justified by real spec data
    verifiable: true
    verification_method: code review
  - description: >-
      Validation script reports field coverage (mapped, warned, unmapped,
      extensions) when run against a spec
    verifiable: true
    verification_method: integration test
  - description: >-
      Constitution-as-node fidelity has been compared against constraint
      flattening with documented observations
    verifiable: true
    verification_method: manual QA
  - description: >-
      10 real specs have been manually translated to IR with zero new field
      categories in the final 3 (Gate 1)
    verifiable: true
    verification_method: manual QA
  - description: >-
      Extension fields crossing the >30% appearance threshold are flagged by
      the validation script
    verifiable: true
    verification_method: unit test
in_scope:
  - IR schema refinement (docs/ir-schema.md updates)
  - Standalone validation script (scripts/validate_coverage.py)
  - 10 manually translated IR test specs (7 real, 3 synthetic)
  - Constitution data gathering (observations, not verdict)
  - Test infrastructure (pytest config, schema field tests)
out_of_scope:
  - Python package scaffolding (Phase 2)
  - Pydantic models (Phase 2)
  - Parser or emitter implementation (Phases 3-4)
  - Constitution keep/kill verdict (Phase 2)
  - CLI framework beyond standalone script (Phase 2)
constraints:
  - Python 3.11+ with PyYAML and pytest only (no additional dependencies)
  - Validation script is standalone .py, not a CLI subcommand
  - Constitution observation only, no verdict
  - Extensions require written justification
  - "Extension fields crossing >30% appearance threshold must be promoted or explicitly rejected"
depends_on: []
related: []
status: in_progress
source_tool: gsd
source_file: .planning/ROADMAP.md
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: the-calibrator
extensions:
  tool: gsd
  data:
    plans_count: 3
    phase_number: 1
    roadmap_position: "Phase 1 of 7"
    requirements:
      - SCHM-01
      - SCHM-05
      - SCHM-06
      - VALD-02
      - VALD-03
      - VALD-04
      - VALD-05
    high_risk_items:
      - "Constitution as separate node type (SCHM-05) - keep/kill deferred to Phase 2"
---

## Summary

Phase 1 of the IronSpec project. This is the foundation phase: stabilize the
canonical IR schema against real spec data before building parsers or a CLI. The
phase operates in three waves: (1) schema refinement with initial test specs,
(2) validation script implementation, (3) Gate 1 execution with all 10 specs.

The meta nature of this translation is notable: this is an IronSpec GSD phase
being translated into IronSpec IR format. The translation itself is part of the
Gate 1 process it describes.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from project slug + phase name + sequence
- `title`: Directly from ROADMAP.md phase heading
- `goal`: Directly from ROADMAP.md phase goal statement
- `acceptance_criteria`: Each success criterion (5) mapped to one AC entry
- `status`: Phase in progress (plan 01 being executed)
- `source_tool`: GSD (hardcoded)
- `type`: spec (feature/requirement specification)

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from PROJECT.md core value + CONTEXT.md phase boundary; multiple source documents contributed
- `in_scope`: Aggregated from ROADMAP.md phase details + CONTEXT.md; not a single list in the source
- `out_of_scope`: Extracted from CONTEXT.md deferred ideas and PROJECT.md out of scope; scattered across documents
- `constraints`: Aggregated from CONTEXT.md decisions (D-04, D-08, D-09) and PROJECT.md constraints; required significant interpretation to flatten into constraint strings

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 run yet
- `blocked_by`: Not blocked
- `emit_targets`: No emitter run
- `parse_warnings`: Manual translation
- `emit_warnings`: No emitter run
- `supersedes`: Original spec

### Extensions (with justification)
- `extensions.gsd.plans_count`: 3 plans in this phase; no IR field for plan count
- `extensions.gsd.phase_number`: Phase sequence number
- `extensions.gsd.roadmap_position`: Position in broader project roadmap (Phase 1 of 7)
- `extensions.gsd.requirements`: GSD phases map to requirement IDs; this traceability has no direct IR equivalent. The IR `id` connects to requirements via external mapping.
- `extensions.gsd.high_risk_items`: GSD ROADMAP.md includes risk callouts per phase; IR has no risk field. Important for understanding implementation decisions but not a spec attribute.

### New field categories discovered
- None. Requirements traceability and risk callouts are GSD execution metadata, not spec content categories. They belong in extensions.
