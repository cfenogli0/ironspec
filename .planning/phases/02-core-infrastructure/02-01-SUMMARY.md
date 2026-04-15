---
phase: 02-core-infrastructure
plan: 01
subsystem: models
tags: [pydantic, python, ir-schema, discriminated-union, validators]

# Dependency graph
requires:
  - phase: 01-ir-schema
    provides: "SCHEMA_FIELDS dict (27 fields), ir-schema.md canonical schema, constitution verdict (kept)"
provides:
  - "Installable ironspec package with 7 Pydantic IR node types"
  - "IRNode base class with cross-field validators and schema version checks"
  - "AnyIRNode discriminated union for type-based deserialization"
  - "AcceptanceCriterion, ParseWarning, EmitWarning, EmitTarget, Extensions sub-models"
  - "JSON Schema export via model_json_schema()"
  - "validate stub (schema.py) for Plan 03 wiring"
affects: [02-02, 02-03, 03-gsd-parser, 04-speckit-parser]

# Tech tracking
tech-stack:
  added: [pydantic>=2.10, ruamel.yaml>=0.18, click>=8.1, hatchling]
  patterns: [discriminated-union-on-type, model-validator-cross-field, src-layout-package]

key-files:
  created:
    - src/ironspec/__init__.py
    - src/ironspec/models/__init__.py
    - src/ironspec/models/base.py
    - src/ironspec/models/spec.py
    - src/ironspec/models/constitution.py
    - src/ironspec/models/phase.py
    - src/ironspec/models/plan.py
    - src/ironspec/models/task.py
    - src/ironspec/models/context.py
    - src/ironspec/models/research.py
    - src/ironspec/models/warnings.py
    - src/ironspec/validate/schema.py
    - tests/test_models.py
    - tests/test_no_llm_deps.py
  modified:
    - pyproject.toml
    - tests/conftest.py

key-decisions:
  - "use_enum_values=True on IRNode model_config so enum fields serialize as strings"
  - "ConstitutionNode kept as full subclass per D-09 verdict from Phase 1"
  - "Schema version compat rejects on major version mismatch only (minor/patch compatible)"
  - "native and unknown source_tools exempt from derived_from requirement"
  - "SpecNode requires min 1 acceptance_criterion via Field(min_length=1)"

patterns-established:
  - "IRNode base -> Literal type subclass pattern for all node types"
  - "model_validator(mode='after') for cross-field conditional requirements"
  - "TypeAdapter(AnyIRNode).validate_python() for discriminated union dispatch"
  - "No LLM deps enforcement via source scanning test"

requirements-completed: [SCHM-02, SCHM-03, SCHM-04, INFR-01, INFR-03]

# Metrics
duration: 3min
completed: 2026-03-30
---

# Phase 2 Plan 1: Package Scaffold & Pydantic Models Summary

**Pydantic v2 IR models for 7 hierarchical node types with discriminated union, cross-field validators, and schema version compat**

## Performance

- **Duration:** 3 min
- **Started:** 2026-03-30T16:45:40Z
- **Completed:** 2026-03-30T16:49:06Z
- **Tasks:** 1
- **Files modified:** 18

## Accomplishments
- Installable `ironspec` package with full pyproject.toml (hatchling build, pydantic/ruamel.yaml/click deps)
- All 7 node types with real Pydantic validators: SpecNode, ConstitutionNode, PhaseNode, PlanNode, TaskNode, ContextNode, ResearchNode
- Cross-field validators enforce blocked_by (when status=blocked) and derived_from (on parsed docs) per SCHM-03
- Schema version compatibility rejects incompatible major versions per SCHM-04
- AnyIRNode discriminated union routes to correct subclass via type field
- 42 tests all passing: instantiation, required fields, enum validation, cross-field rules, schema version, discriminated union, JSON Schema export, no-LLM-deps

## Task Commits

Each task was committed atomically:

1. **Task 1: Package scaffold, Pydantic models, test infrastructure** - `ddefd35` (feat)

## Files Created/Modified
- `pyproject.toml` - Full package definition with hatchling, dependencies, CLI entry point
- `src/ironspec/__init__.py` - Package version `__version__ = "0.2.0"`
- `src/ironspec/models/base.py` - IRNode base model, NodeType/StatusEnum/SourceToolEnum enums, cross-field validators
- `src/ironspec/models/warnings.py` - WarningSeverity, ParseWarning, EmitWarning, EmitTarget, Extensions, AcceptanceCriterion
- `src/ironspec/models/spec.py` - SpecNode with goal, acceptance_criteria, scope fields
- `src/ironspec/models/constitution.py` - ConstitutionNode with principles
- `src/ironspec/models/phase.py` - PhaseNode with goal, children, acceptance_criteria
- `src/ironspec/models/plan.py` - PlanNode with goal, children
- `src/ironspec/models/task.py` - TaskNode with description, acceptance_criteria
- `src/ironspec/models/context.py` - ContextNode with content
- `src/ironspec/models/research.py` - ResearchNode with content, domain
- `src/ironspec/models/__init__.py` - Public API exports and AnyIRNode discriminated union
- `src/ironspec/validate/schema.py` - ValidationResult dataclass and validate_document stub
- `src/ironspec/cli/__init__.py` - Empty init for CLI package
- `tests/conftest.py` - 7 fixtures (one per node type) plus parsed_spec variant
- `tests/test_models.py` - 34 tests across 7 test classes
- `tests/test_no_llm_deps.py` - 2 tests: source scan + pyproject.toml check

## Decisions Made
- `use_enum_values=True` on model_config: enum fields serialize as plain strings not Enum instances, matching IR document format expectations
- ConstitutionNode kept as full subclass with `principles: list[str]` field per D-09 constitution verdict
- Schema version compat checks major version only: 0.1.0 and 0.2.0 are compatible (both major 0), 1.0.0 vs 0.x is incompatible
- `native` and `unknown` source_tool values exempt from derived_from requirement (directly authored or unidentified docs)
- SpecNode requires at least 1 acceptance criterion via `Field(min_length=1)`; other node types allow empty lists

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Case-sensitive regex in schema version test**
- **Found during:** Task 1 (test execution)
- **Issue:** Test regex `schema.*incompatible.*major version mismatch` didn't match Pydantic error message starting with capital "Schema"
- **Fix:** Added `(?i)` case-insensitive flag to regex
- **Files modified:** tests/test_models.py
- **Verification:** Test passes with corrected regex
- **Committed in:** ddefd35 (part of task commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Trivial regex fix, no scope impact.

## Issues Encountered
None.

## Known Stubs
- `src/ironspec/validate/schema.py`: `validate_document()` raises `NotImplementedError` -- intentional stub for Plan 03 CLI wiring
- `src/ironspec/cli/__init__.py`: Empty package init -- CLI implementation is Plan 03

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- All model exports stable for Plan 02 (frontmatter I/O) and Plan 03 (CLI validation)
- `AnyIRNode` discriminated union ready for I/O layer deserialization
- ParseWarning/EmitWarning sub-models ready for parser/emitter phases

## Self-Check: PASSED

All 14 created files verified present. Commit ddefd35 verified in git log.

---
*Phase: 02-core-infrastructure*
*Completed: 2026-03-30*
