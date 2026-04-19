---
phase: 05-vault-dag-wiring
plan: "04"
subsystem: gsd-emitter
tags: [emitter, constitution, gsd, conventions, d-05]
dependency_graph:
  requires:
    - src/ironspec/emitters/gsd.py
    - src/ironspec/models/constitution.py
    - src/ironspec/models/warnings.py
  provides:
    - src/ironspec/emitters/_conventions_emit.py
    - .planning/codebase/CONVENTIONS.md (emitted artifact in GSD projects)
  affects:
    - src/ironspec/emitters/gsd.py (ConstitutionNode dispatch added)
tech_stack:
  added: []
  patterns:
    - Heading-grouped markdown from colon-prefix principles
    - Lazy import of _conventions_emit inside emit_gsd to mirror _plan, _roadmap pattern
key_files:
  created:
    - src/ironspec/emitters/_conventions_emit.py
    - tests/test_gsd_emitter_constitution.py
  modified:
    - src/ironspec/emitters/gsd.py
decisions:
  - "Inline _parse_conventions() in test for round-trip because no _conventions.py parser module exists yet"
  - "Lazy import of emit_conventions inside emit_gsd (consistent with existing conditional dispatch pattern)"
  - "empty_constitution warning code prefixed gsd.emit (parallel to speckit.emit in _constitution.py)"
metrics:
  duration: "~8 min"
  completed: "2026-04-19"
  tasks_completed: 1
  files_changed: 3
---

# Phase 05 Plan 04: ConstitutionNode GSD Emitter Summary

**One-liner:** emit_conventions() produces CONVENTIONS.md grouped by colon-prefix heading from ConstitutionNode principles, wired into emit_gsd() as D-05 completion.

## What Was Built

Created `_conventions_emit.py` with `emit_conventions(constitution_node, provenance_fn)` that:
- Groups principles by `{Heading}: {text}` prefix into `## Heading` sections
- Places unprefixed principles under `## General`
- Appends `## Constraints` from `IRNode.constraints` when present
- Returns `("", [warning])` when no principles (warning code: `gsd.emit.empty_constitution`)
- Appends provenance footer via `provenance_fn`

Extended `emit_gsd()` in `gsd.py`:
- Collects `constitution_nodes = [n for n in nodes if n.type == "constitution"]`
- Calls `emit_conventions(const_node, build_provenance_footer)` on first ConstitutionNode
- Creates `.planning/codebase/CONVENTIONS.md` only when content is non-empty
- Does not create `codebase/` directory if no ConstitutionNode present (backward-compat)

Tests (8 methods across 3 classes):
- `TestEmitConventions`: 5 unit tests for `emit_conventions` directly
- `TestGSDEmitterConstitution`: 2 integration tests via `emit_gsd`
- `TestConventionRoundTrip`: 1 round-trip test -- principles survive emit + inline parse

## Commits

| Task | Type | Hash | Description |
|------|------|------|-------------|
| RED  | test | 0200947 | add failing tests for ConstitutionNode GSD emission |
| GREEN | feat | ac088f1 | add ConstitutionNode GSD emitter and integrate into emit_gsd |

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] No _conventions.py parser for round-trip test**

- **Found during:** Task 1 (writing TestConventionRoundTrip)
- **Issue:** Plan says "parse the output with the convention parser from _conventions.py" but no such parser module exists in the codebase
- **Fix:** Implemented `_parse_conventions()` as an inline helper inside the test module. It reconstructs `{Heading}: {text}` principles from the emitted markdown headings and bullet items. This validates round-trip fidelity without requiring a parser module that is out of scope for this plan.
- **Files modified:** tests/test_gsd_emitter_constitution.py only
- **Commit:** ac088f1 (included in GREEN)

## Known Stubs

None -- all content paths are wired. `emit_conventions` produces real output from real ConstitutionNode data.

## Threat Flags

None. The only trust boundary (T-05-09) was evaluated: `_conventions_emit.py` writes only to `.planning/codebase/CONVENTIONS.md` under the caller-provided `output_path`. No new network surface or auth paths introduced.

## Self-Check

Files created:
- src/ironspec/emitters/_conventions_emit.py: EXISTS
- tests/test_gsd_emitter_constitution.py: EXISTS

Files modified:
- src/ironspec/emitters/gsd.py: contains `constitution_nodes` and `CONVENTIONS.md`

Commits:
- 0200947: EXISTS (test RED)
- ac088f1: EXISTS (feat GREEN)

Tests: 8 passed (178 total suite with no regressions vs pre-existing failures)

## Self-Check: PASSED
