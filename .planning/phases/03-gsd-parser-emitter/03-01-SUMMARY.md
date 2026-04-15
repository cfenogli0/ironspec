---
phase: 03-gsd-parser-emitter
plan: 01
subsystem: parsers
tags: [gsd, parser, markdown, roadmap, raw-import, sha256, drift-detection]

# Dependency graph
requires:
  - phase: 02-core-infrastructure
    provides: Pydantic IR node models (SpecNode, PhaseNode, ContextNode, ResearchNode), Extensions sub-model, ParseWarning, frontmatter I/O
provides:
  - ironspec.parsers package with public API (parse_gsd_project, parse_gsd_phase, detect_gsd)
  - Raw import registry with JSON persistence and per-file drift detection
  - ROADMAP.md extractor handling both list-item and heading-block phase patterns
  - GSD project parser producing SpecNode + PhaseNodes + ContextNodes + ResearchNodes + raw imports with full derived_from provenance
  - Three-indicator GSD auto-detection (D-21)
affects: [03-02-plan-parsing, 03-03-emitter, 03-04-round-trip, 04-speckit-parser]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Two-level parser API: parse_gsd_project for full trees, parse_gsd_phase for incremental"
    - "Raw imports use source_tool=native to sidestep the derived_from validator (Pitfall 2)"
    - "JSON registry file for per-file checksum tracking (D-17)"
    - "Unmapped ROADMAP fields produce ParseWarning instead of silent drops (PARS-05)"
    - "Regex-merge pattern: list items + heading detail blocks are extracted independently and merged by phase number"

key-files:
  created:
    - src/ironspec/parsers/__init__.py
    - src/ironspec/parsers/gsd.py
    - src/ironspec/parsers/_roadmap.py
    - src/ironspec/parsers/_registry.py
    - tests/test_gsd_parser.py
  modified:
    - tests/conftest.py

key-decisions:
  - "Raw imports always use source_tool=native; only parser-generated IR nodes use source_tool=gsd with derived_from pointing at the raw import"
  - "Success-criteria regex terminates on the first non-numbered line to avoid swallowing the Plans section"
  - "parse_gsd_phase falls back to a synthetic derived_from id when called without a project-level ROADMAP raw import"
  - "PhaseNode.children lists parsed child IDs plus raw import IDs for PLAN files (PlanNode construction is deferred to plan 03-02)"
  - "Governance keywords trigger an info-level parse_warning rather than fabricating a ConstitutionNode (PARS-08)"

patterns-established:
  - "Private helpers (_roadmap.py, _registry.py) keep gsd.py focused on orchestration"
  - "Every parser-created IR node carries extensions.gsd.data with source_type, phase_number, or raw_import flag"
  - "Phase number normalization via _pad_phase_number handles both bare (1) and decimal (2.1) phases"

requirements-completed: [PARS-01, PARS-03, PARS-04, PARS-05, PARS-06, PARS-07, PARS-08]

# Metrics
duration: 6min
completed: 2026-04-13
---

# Phase 3 Plan 01: GSD Parser Core Summary

**GSD parser scaffold with ROADMAP.md extraction, per-file raw imports with SHA-256 checksums, and three-indicator auto-detection — ready for PLAN.md task extraction in plan 03-02.**

## Performance

- **Duration:** ~6 min
- **Started:** 2026-04-13T22:40:20Z
- **Completed:** 2026-04-13T22:46:18Z
- **Tasks:** 2 (both TDD)
- **Files modified:** 6

## Accomplishments

- ironspec.parsers package with public API: parse_gsd_project, parse_gsd_phase, detect_gsd
- Registry class with JSON load/save and drift detection (has_changed)
- create_raw_import produces ContextNodes with source_tool=native, SHA-256 checksum, verbatim content, and extensions.gsd.raw_import=True
- ROADMAP.md extractor handling list-item phases, heading-block phases, goal/depends_on/success_criteria extraction, and overview/milestones sections
- Full parse_gsd_project that builds SpecNode + PhaseNodes + ContextNodes + ResearchNodes + raw imports with correct derived_from provenance chains
- parse_gsd_phase for single-phase incremental parse without a SpecNode
- Three-indicator auto-detection per D-21 (ROADMAP.md + phases/ dir + at least one PLAN.md)
- 34 new tests covering detection, raw imports, registry, ROADMAP extraction, full project parse, and single-phase parse
- Verified against the live IronSpec .planning/: 59 nodes, 7 phases, zero missing derived_from links

## Task Commits

Each task used TDD (RED then GREEN):

1. **Task 1 RED: failing tests for parser scaffold, detection, registry** - `cd0477a` (test)
2. **Task 1 GREEN: parsers package, registry, raw imports, detect_gsd** - `4de4c83` (feat)
3. **Task 2 RED: failing tests for ROADMAP extraction and full parse** - `a4e4ac7` (test)
4. **Task 2 GREEN: _roadmap.py and full parse_gsd_project/parse_gsd_phase** - `5bd5245` (feat)

## Files Created/Modified

- `src/ironspec/parsers/__init__.py` - Public API surface re-exporting from gsd.py
- `src/ironspec/parsers/gsd.py` - Parser orchestrator, detect_gsd, project/phase assembly
- `src/ironspec/parsers/_roadmap.py` - ROADMAP.md regex extractors (phases, overview, success criteria)
- `src/ironspec/parsers/_registry.py` - Registry class, file_checksum, create_raw_import
- `tests/test_gsd_parser.py` - 34 tests covering detection, raw imports, registry, ROADMAP extraction, full parse, and single-phase parse
- `tests/conftest.py` - Added gsd_project_tree, gsd_minimal_tree, gsd_incomplete_tree fixtures

## Decisions Made

- Raw imports always carry source_tool=native. The alternative (source_tool=gsd + self-referential derived_from) would violate the base IRNode validator documented in research Pitfall 2. Parser-generated IR nodes use source_tool=gsd with derived_from pointing at the corresponding raw import id, keeping the provenance chain linear.
- Success-criteria extraction stops at the first line that does not match the numbered-item pattern. The initial regex (greedy until blank line) swallowed the trailing Plans section because phase detail blocks have no blank separator before Plans. A line-by-line walk is both clearer and more resilient to ROADMAP format variation.
- PLAN.md handling in this plan creates only the raw import and stores its id in PhaseNode.children. Full PlanNode + TaskNode construction lives in plan 03-02 per the task spec.
- parse_gsd_phase requires a non-None derived_from to satisfy the IRNode validator but has no ROADMAP context when called in isolation. The helper `_synthetic_phase_derived_from` produces a deterministic stub id; plan 03-02 may refine this once the registry lookup path is wired.
- Governance keyword detection (constitution, principles, governed by, governance) emits a PARS-08 info warning rather than constructing a ConstitutionNode. This keeps GSD out of the constitution-fabrication business while still surfacing the content for human review.

## Deviations from Plan

None — plan executed exactly as written. The success-criteria regex required a second iteration to handle the terminator case, but that was caught by the test suite inside the GREEN phase, not a scope change.

## Issues Encountered

- Initial `_SUCCESS_RE` regex kept matching past the success criteria block into the Plans section because the phase detail body has no blank line between them. Replaced with a two-step extractor that walks lines after the `**Success Criteria**` header and stops at the first non-numbered line. Caught by `test_extract_phases_pulls_goal_and_success_criteria` and fixed in place before commit.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- Plan 03-02 can consume the raw import ContextNodes for each `*PLAN.md` (already in `PhaseNode.children`) and add PlanNode + TaskNode construction by parsing the XML `<task>` blocks per research Pattern 2.
- The Registry class is ready for supersedes-chain wiring (PARS-09) in a later plan: checksum comparison via `Registry.has_changed` already works end-to-end.
- Live IronSpec `.planning/` parses cleanly (59 nodes, no validator errors), so plan 03-04 round-trip testing has an immediate baseline.

## Self-Check: PASSED

Verification performed before writing this summary:

- `python -m pytest tests/test_gsd_parser.py -x -q` - 34 passed
- `python -m pytest tests/ -q` - 122 passed (no regressions)
- `python -c "from ironspec.parsers import parse_gsd_project, detect_gsd; print('imports OK')"` - OK
- `python -c "from ironspec.parsers import detect_gsd; from pathlib import Path; print(detect_gsd(Path('.')))"` - `{'tool': 'gsd', 'confidence': 'high'}`
- Live parse of this project's .planning/ returns 59 nodes with zero missing derived_from links across 7 PhaseNodes, 1 SpecNode, 48 ContextNodes, 3 ResearchNodes

---
*Phase: 03-gsd-parser-emitter*
*Completed: 2026-04-13*
