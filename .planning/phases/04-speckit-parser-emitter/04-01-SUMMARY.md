---
phase: 04-speckit-parser-emitter
plan: 01
subsystem: parser
tags: [speckit, parsing, ir, pydantic, markdown, regex, speckit-parser]

requires:
  - phase: 03-gsd-parser-emitter
    provides: "Registry, create_raw_import, file_checksum, GSD parser patterns (detect/parse entry point, _roadmap.py/_plan.py sub-module structure)"
  - phase: 02-core-infrastructure
    provides: "All 7 IR node Pydantic models: SpecNode, PhaseNode, TaskNode, ConstitutionNode, ContextNode, PlanNode, ResearchNode"
provides:
  - "parse_speckit_project(root) -> flat list of IR nodes from .specify/ directory"
  - "detect_speckit(root) -> confidence heuristic (high/low/none)"
  - "_specification.py: extract_features, extract_acceptance_criteria, extract_scope"
  - "_constitution.py: parse_constitution -> ConstitutionNode with numbered principles"
  - "_tasks.py: parse_tasks, correlate_tasks with orphan detection"
  - "_technical_plan.py: extract_constraints from ## Constraints section"
  - "20 parser unit tests covering all node types and edge cases"
  - "speckit_project_tree and speckit_minimal_tree pytest fixtures"
affects:
  - 04-speckit-parser-emitter (plans 02-03 use parse_speckit_project as input)
  - 05-vault-integration (vault layer consumes IR node list from this parser)

tech-stack:
  added: []
  patterns:
    - "SpecKit sub-module pattern: speckit.py entry + _specification/_constitution/_tasks/_technical_plan sub-modules (mirrors GSD _roadmap/_plan split)"
    - "One raw ContextNode per .specify/ project with per-file checksums (D-16)"
    - "governed_by edges wired from PhaseNode -> ConstitutionNode (D-01)"
    - "Constraints applied from technical-plan.md only, not constitution.md (D-02)"
    - "Status inference from task completion ratio with speckit.status_inferred warning always emitted"
    - "Orphan tasks (no feature heading) attached to SpecNode children with speckit.task_unmatched warning"
    - "Feature boundaries via primary regex (## Feature N: Title) with heuristic fallback + speckit.feature_boundary_heuristic warning"

key-files:
  created:
    - src/ironspec/parsers/speckit.py
    - src/ironspec/parsers/_specification.py
    - src/ironspec/parsers/_constitution.py
    - src/ironspec/parsers/_tasks.py
    - src/ironspec/parsers/_technical_plan.py
    - tests/test_speckit_parser.py
  modified:
    - src/ironspec/parsers/__init__.py
    - tests/conftest.py

key-decisions:
  - "Orphan task detection relies on position relative to ## Feature N headings in tasks.md; tasks appearing before the first heading get feature_ref=None and become SpecNode children"
  - "speckit.status_inferred warning always emitted on PhaseNodes (even when no tasks present, status=draft is still 'inferred')"
  - "Raw import uses source_tool=native (no derived_from) following the same pattern as GSD raw imports"
  - "SpecNode.acceptance_criteria always populated with a synthetic 'All features complete' criterion to satisfy min_length=1 validator on SpecNode"

patterns-established:
  - "Task 1 (sub-modules) committed separately from Task 2 (entry point + tests) for bisectability"
  - "Orphan task fixture: orphan must appear before the first ## Feature heading in tasks.md to get feature_ref=None"

requirements-completed: [PARS-02]

duration: 19min
completed: 2026-04-19
---

# Phase 04 Plan 01: SpecKit Parser Summary

**SpecKit parser parsing .specify/ directories into flat IR node lists: ConstitutionNode with numbered principles, PhaseNodes with governed_by edges, TaskNodes correlated by feature heading, one raw import with per-file SHA-256 checksums**

## Performance

- **Duration:** 19 min
- **Started:** 2026-04-19T00:04:41Z
- **Completed:** 2026-04-19T00:23:41Z
- **Tasks:** 2
- **Files modified:** 8

## Accomplishments

- Built 4 parser sub-modules following the GSD _roadmap/_plan structural pattern
- Built `parse_speckit_project` entry point producing a correct 9-node tree from a full .specify/ directory
- Wired `governed_by` edges (PhaseNode -> ConstitutionNode) and constraint sourcing from technical-plan.md only
- 20 parser tests passing covering detection, node types, task correlation, orphans, checksums, status inference, acceptance criteria
- Public API exported via parsers/__init__.py

## Task Commits

1. **Task 1: Build parser sub-modules** - `158e638` (feat)
2. **Task 2: Entry point, __init__, conftest, tests** - `b3afa12` (feat)

## Files Created/Modified

- `src/ironspec/parsers/_specification.py` - extract_features (numbered + heuristic fallback), extract_acceptance_criteria, extract_scope
- `src/ironspec/parsers/_constitution.py` - parse_constitution returning ConstitutionNode with bold-titled and plain numbered principles
- `src/ironspec/parsers/_tasks.py` - parse_tasks (checkbox extraction with feature_ref tracking), correlate_tasks (strict match + orphan pool)
- `src/ironspec/parsers/_technical_plan.py` - extract_constraints from ## Constraints section
- `src/ironspec/parsers/speckit.py` - detect_speckit, parse_speckit_project, _project_slug, _infer_status_from_tasks
- `src/ironspec/parsers/__init__.py` - added detect_speckit, parse_speckit_project to public API
- `tests/conftest.py` - added speckit_project_tree and speckit_minimal_tree fixtures
- `tests/test_speckit_parser.py` - 20 tests in TestDetectSpeckit and TestParseSpeckitProject

## Decisions Made

- Orphan task detection: tasks appearing before the first `## Feature N` heading in tasks.md receive `feature_ref=None` and attach to SpecNode children with `speckit.task_unmatched` warning. Tasks after a feature heading inherit that feature's number via position tracking.
- `speckit.status_inferred` warning always emitted on PhaseNodes (even no-task case where status defaults to draft), matching plan spec of "emit always".
- `SpecNode.acceptance_criteria` populated with synthetic "All features complete" criterion to satisfy Pydantic `min_length=1` validator on SpecNode model.
- Raw import uses `source_tool="native"` and `derived_from=None` (root of derivation chain), matching the GSD raw import pattern from Phase 3.

## Deviations from Plan

None - plan executed exactly as written. One test fixture adjustment needed: the `test_orphan_tasks` fixture was updated so the orphan task appears before the first `## Feature` heading (not after), which is the correct semantic for an unattributed task.

## Issues Encountered

- Pre-existing Gate 2 round-trip failure in `test_gsd_roundtrip.py::TestGsdRoundTripIntegration::test_real_project_passed` caused by recently-added `04-PATTERNS.md` content. This failure existed before this plan and is out of scope. All 118 non-roundtrip tests pass.

## Next Phase Readiness

- `parse_speckit_project` is ready for use by plan 04-02 (SpecKit emitter) and 04-03 (round-trip tests)
- The `speckit_project_tree` fixture is ready for round-trip tests in 04-03
- No blockers

---
*Phase: 04-speckit-parser-emitter*
*Completed: 2026-04-19*
