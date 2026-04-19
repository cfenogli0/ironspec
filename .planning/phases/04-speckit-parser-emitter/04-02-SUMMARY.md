---
phase: 04-speckit-parser-emitter
plan: 02
subsystem: emitter
tags: [speckit, emitter, ir, markdown, speckit-emitter]

requires:
  - phase: 04-speckit-parser-emitter
    plan: 01
    provides: "parse_speckit_project, speckit_project_tree fixture, PhaseNode/ConstitutionNode/TaskNode patterns"
  - phase: 03-gsd-parser-emitter
    provides: "emit_gsd, EmitResult, build_provenance_footer, _ext_data, _is_raw_import (all reused)"
provides:
  - "emit_speckit(nodes, output_path, overwrite) -> EmitResult producing .specify/ directory"
  - "_specification.py: emit_specification generates Feature N headings with AC and scope"
  - "_constitution.py: emit_constitution generates numbered principles list"
  - "_tasks.py: emit_tasks groups checkboxes by feature with orphan section support"
  - "_technical_plan.py: emit_technical_plan collects deduped constraints from PhaseNodes"
  - "15 emitter unit tests covering all output files, provenance, EMIT-05, overwrite, failure cases"
affects:
  - 04-speckit-parser-emitter (plan 03 uses emit_speckit as the emit half of round-trip)

tech-stack:
  added: []
  patterns:
    - "lines: list[str] pattern for all 4 sub-modules (mirrors _roadmap.py/_plan.py)"
    - "emit_constitution and emit_tasks return (str, list[EmitWarning]) tuples; emit_specification returns str only"
    - "Reuse build_provenance_footer, EmitResult, _ext_data, _is_raw_import directly from gsd.py (no duplication)"
    - "emit_speckit skips constitution.md if no ConstitutionNode; skips tasks.md if no TaskNodes"
    - "Technical plan deduplicates constraints across PhaseNodes preserving order"
    - "Feature order resolved from spec_node.children first, extensions.data.feature_number fallback"

key-files:
  created:
    - src/ironspec/emitters/_specification.py
    - src/ironspec/emitters/_constitution.py
    - src/ironspec/emitters/_tasks.py
    - src/ironspec/emitters/_technical_plan.py
    - src/ironspec/emitters/speckit.py
    - tests/test_speckit_emitter.py
  modified:
    - src/ironspec/emitters/__init__.py

key-decisions:
  - "emit_constitution and emit_tasks return (str, list[EmitWarning]) tuples to propagate sub-module warnings to EmitResult; emit_specification returns str only since it has no warning path"
  - "Reuse build_provenance_footer, EmitResult, _ext_data, _is_raw_import from gsd.py directly via import -- no duplication, mirrors PATTERNS.md shared-pattern guidance"
  - "constitution.md omitted (no warning) when no ConstitutionNode is present -- absence is normal when source had none"
  - "tasks.md omitted when no TaskNodes present -- keeps output minimal for spec-only projects"
  - "Feature order in emitter resolved from spec_node.children (insertion order) with extensions.data.feature_number fallback for nodes not in children list"

duration: 12min
completed: 2026-04-19
---

# Phase 04 Plan 02: SpecKit Emitter Summary

**SpecKit emitter reconstructing .specify/ directory (specification.md, constitution.md, technical-plan.md, tasks.md) from IR nodes with provenance footers and EMIT-05 deep-copy read-only guarantee**

## Performance

- **Duration:** 12 min
- **Completed:** 2026-04-19
- **Tasks:** 2
- **Files modified:** 7

## Accomplishments

- Built 4 emitter sub-modules following the lines: list[str] pattern from _roadmap.py/_plan.py
- Built `emit_speckit` entry point that reuses EmitResult, build_provenance_footer, _ext_data, _is_raw_import from gsd.py with no duplication
- EMIT-05 deep copy at entry point guards all downstream sub-module calls
- Threat mitigations T-04-04 (hardcoded file names, no path traversal) and T-04-05 (provenance footer on every file) implemented
- 15 emitter tests passing covering all files, provenance, overwrite, EMIT-05, minimal node set, no-spec-node failure
- Public API updated: emit_speckit exported from ironspec.emitters

## Task Commits

1. **Task 1: Build emitter sub-modules** - `5396618` (feat)
2. **Task 2: Entry point, __init__, and emitter tests** - `1f2e756` (feat)

## Files Created/Modified

- `src/ironspec/emitters/_specification.py` - emit_specification: Feature N headings with Acceptance Criteria, In Scope, Out of Scope, provenance footer
- `src/ironspec/emitters/_constitution.py` - emit_constitution: numbered principles list with optional Constraints section, empty_constitution warning
- `src/ironspec/emitters/_tasks.py` - emit_tasks: checkboxes grouped by feature, Unassigned Tasks section for orphans, provenance footer
- `src/ironspec/emitters/_technical_plan.py` - emit_technical_plan: deduped constraints from all PhaseNodes, no_constraints warning, stack/architecture extension passthrough
- `src/ironspec/emitters/speckit.py` - emit_speckit: entry point with deep copy, node indexing, file generation, FileExistsError guard
- `src/ironspec/emitters/__init__.py` - added emit_speckit to public API
- `tests/test_speckit_emitter.py` - 15 tests in TestEmitSpeckit class

## Decisions Made

- `emit_constitution` and `emit_tasks` return `(str, list[EmitWarning])` tuples; `emit_specification` returns `str` only since it has no warning path. This keeps the signature consistent with the warning surface of each sub-module.
- Reuse `build_provenance_footer`, `EmitResult`, `_ext_data`, `_is_raw_import` from gsd.py directly via import -- no duplication, mirrors PATTERNS.md shared-pattern guidance.
- `constitution.md` omitted (no warning) when no ConstitutionNode is present -- absence is normal when source had none.
- `tasks.md` omitted when no TaskNodes present -- keeps output minimal for spec-only projects.

## Deviations from Plan

None - plan executed exactly as written.

## Known Stubs

None.

## Threat Flags

None. T-04-04 (file path traversal) mitigated: all output filenames are hardcoded constants (specification.md, constitution.md, technical-plan.md, tasks.md) with no user-derived path components. T-04-05 (provenance repudiation) mitigated: provenance footer on every emitted file via build_provenance_footer.

## Self-Check: PASSED

- src/ironspec/emitters/_specification.py: FOUND
- src/ironspec/emitters/_constitution.py: FOUND
- src/ironspec/emitters/_tasks.py: FOUND
- src/ironspec/emitters/_technical_plan.py: FOUND
- src/ironspec/emitters/speckit.py: FOUND
- tests/test_speckit_emitter.py: FOUND
- Commit 5396618: FOUND
- Commit 1f2e756: FOUND
- 15/15 emitter tests: PASS

---
*Phase: 04-speckit-parser-emitter*
*Completed: 2026-04-19*
