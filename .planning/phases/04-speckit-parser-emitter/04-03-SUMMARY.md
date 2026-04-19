---
phase: 04-speckit-parser-emitter
plan: 03
subsystem: testing
tags: [speckit, round-trip, gate2, fixtures, integration-tests]

requires:
  - phase: 04-speckit-parser-emitter
    plan: 01
    provides: "parse_speckit_project, extract_features, extract_acceptance_criteria, extract_scope, parse_tasks, correlate_tasks, parse_constitution, extract_constraints"
  - phase: 04-speckit-parser-emitter
    plan: 02
    provides: "emit_speckit, emit_specification, emit_constitution, emit_tasks, emit_technical_plan"
  - phase: 03-gsd-parser-emitter
    provides: "round_trip_test, RoundTripReport, compare_nodes (ironspec.testing.round_trip)"

provides:
  - "5 synthetic .specify/ fixture directories covering: full project, minimal, multi-feature, missing optional files, edge cases"
  - "tests/test_speckit_roundtrip.py: 16 tests across TestSpeckitRoundTrip, TestGate2, TestRoundTripFieldPreservation"
  - "Gate 2 evidence: all 5 SpecKit specs pass round-trip with zero unexplained diffs"
  - "extract_preamble() helper in _specification.py for pre-subsection context extraction"
  - "Bug fixes: 5 parser/emitter round-trip correctness bugs auto-fixed"

affects:
  - 05-vault-integration (round-trip fidelity proven; vault layer can rely on parse/emit correctness)

tech-stack:
  added: []
  patterns:
    - "FIXTURE_DIR = Path(__file__).parent / 'fixtures' / 'speckit' -- fixture constant pattern"
    - "_run_roundtrip + _assert_gate2 helper pattern (mirrors GSD TestGate2 pattern)"
    - "parse_and_roundtrip helper in field preservation tests returns (original, rt, report) triple"
    - "SpecNode.context = overview text before first ## heading (not full spec_body)"
    - "PhaseNode.context = preamble text before first ### subsection (not full feature_body)"
    - "Constraint/scope extractors stop at --- provenance footer to avoid parsing footer as items"
    - "Orphan tasks emitted BEFORE feature sections in tasks.md to preserve position-based IDs"

key-files:
  created:
    - tests/test_speckit_roundtrip.py
    - tests/fixtures/speckit/full-project/.specify/specification.md
    - tests/fixtures/speckit/full-project/.specify/constitution.md
    - tests/fixtures/speckit/full-project/.specify/technical-plan.md
    - tests/fixtures/speckit/full-project/.specify/tasks.md
    - tests/fixtures/speckit/minimal/.specify/specification.md
    - tests/fixtures/speckit/multi-feature/.specify/specification.md
    - tests/fixtures/speckit/multi-feature/.specify/constitution.md
    - tests/fixtures/speckit/multi-feature/.specify/technical-plan.md
    - tests/fixtures/speckit/multi-feature/.specify/tasks.md
    - tests/fixtures/speckit/missing-optional/.specify/specification.md
    - tests/fixtures/speckit/missing-optional/.specify/tasks.md
    - tests/fixtures/speckit/edge-cases/.specify/specification.md
    - tests/fixtures/speckit/edge-cases/.specify/constitution.md
    - tests/fixtures/speckit/edge-cases/.specify/technical-plan.md
    - tests/fixtures/speckit/edge-cases/.specify/tasks.md
  modified:
    - src/ironspec/parsers/speckit.py
    - src/ironspec/parsers/_specification.py
    - src/ironspec/parsers/_constitution.py
    - src/ironspec/parsers/_technical_plan.py
    - src/ironspec/emitters/_tasks.py

key-decisions:
  - "PhaseNode.context stores preamble before first ### subsection (not full feature_body) to prevent Background section duplication during round-trip"
  - "SpecNode.context stores overview before first ## heading (not full spec_body) to prevent double-h1 and double-feature-section during round-trip"
  - "Constraint/scope extractors stop at --- line to avoid parsing IronSpec provenance footers as list items"
  - "Orphan tasks emitted first in tasks.md (before feature sections) to preserve sequential task IDs across round-trip"
  - "edge-cases fixture uses all-heuristic headings (no numbered ## Feature N:) so all 3 features trigger speckit.feature_boundary_heuristic warning"

requirements-completed: [TRIP-02, TRIP-04]

duration: 60min
completed: 2026-04-19
---

# Phase 04 Plan 03: SpecKit Round-Trip Integration Tests Summary

**5 synthetic SpecKit fixtures across full-project/minimal/multi-feature/missing-optional/edge-cases passing Gate 2 round-trip with zero unexplained diffs after fixing 5 parser/emitter bugs found during fixture validation**

## Performance

- **Duration:** ~60 min
- **Started:** 2026-04-19T02:01:41Z
- **Completed:** 2026-04-19
- **Tasks:** 2
- **Files modified:** 21

## Accomplishments

- Created 5 synthetic .specify/ fixture directories (15 total .md files) covering all edge cases per D-07/D-08
- Written 16 integration tests across 3 test classes covering basic mechanics, Gate 2 execution, and field preservation
- Found and fixed 5 round-trip bugs in parser/emitter discovered during fixture validation
- All 5 Gate 2 fixtures pass with zero unexplained diffs
- Full test suite: 171 tests pass (2 pre-existing GSD failures excluded as out-of-scope)

## Task Commits

1. **Task 1: 5 fixture directories + round-trip bug fixes** - `8f5f095` (feat)
2. **Task 2: Round-trip integration tests** - `37372bf` (feat)

## Files Created/Modified

**Created fixtures:**
- `tests/fixtures/speckit/full-project/.specify/` -- 2 features, all 4 files, bold-titled principles
- `tests/fixtures/speckit/minimal/.specify/` -- 1 feature, specification.md only
- `tests/fixtures/speckit/multi-feature/.specify/` -- 4 features, plain-numbered principles, orphan tasks
- `tests/fixtures/speckit/missing-optional/.specify/` -- 2 features, no constitution/technical-plan
- `tests/fixtures/speckit/edge-cases/.specify/` -- 3 heuristic features, h3 constraints, [X] checkboxes, [T-001] IDs

**Created test file:**
- `tests/test_speckit_roundtrip.py` -- 16 tests in 3 classes

**Modified parser/emitter (bug fixes):**
- `src/ironspec/parsers/speckit.py` -- PhaseNode.context uses preamble; SpecNode.context uses pre-## overview
- `src/ironspec/parsers/_specification.py` -- add extract_preamble(); fix extract_scope to stop at --- footer
- `src/ironspec/parsers/_constitution.py` -- fix _extract_constraints_section to stop at --- footer
- `src/ironspec/parsers/_technical_plan.py` -- fix extract_constraints to stop at --- footer
- `src/ironspec/emitters/_tasks.py` -- emit orphan tasks before feature sections

## Decisions Made

- `PhaseNode.context` set to preamble text only (before first `###` subsection). Previously stored the full feature_body, causing the emitter to write `### Background` wrapping all subsections (including AC and scope), then re-parse to produce a different full body structure. The preamble-only approach is round-trip stable.
- `SpecNode.context` set to overview paragraph(s) before the first `##` heading. Previously stored `spec_body[:500]` which included the `# Title` h1 and feature headings, causing double-title and double-feature-section on re-emit.
- All constraint/scope extractors now stop matching at `\n---\s*\n` (the IronSpec provenance footer separator) to prevent footer content from being parsed as list items.
- Orphan tasks emitted first in tasks.md (in `## Unassigned Tasks` section before feature sections) so that the sequential position-based task IDs (`speckit-{slug}-task-{N:03d}`) assigned by the parser remain stable across round-trips.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] SpecNode.context included h1 and feature headings causing double-heading on re-emit**
- **Found during:** Task 1 round-trip validation
- **Issue:** Parser stored `spec_body[:500]` as context. Emitter wrote h1 from title then wrote context as overview paragraph -- resulting in double h1. Additionally, context included `## Feature N:` headings that were re-emitted as feature sections (causing duplicate feature sections).
- **Fix:** Strip leading h1 from spec_body; then take only text before the first `##` heading as overview.
- **Files modified:** `src/ironspec/parsers/speckit.py`
- **Commit:** `8f5f095`

**2. [Rule 1 - Bug] PhaseNode.context stored full feature_body causing Background section duplication**
- **Found during:** Task 1 round-trip validation
- **Issue:** Parser stored full feature_body (goal + ### AC + ### In Scope + ...) as context. Emitter conditional: if context != goal, writes `### Background\n\n{context}`. Context included all subsection markers, so Background was written wrapping all subsections. Re-parse got a doubly-nested structure.
- **Fix:** Add `extract_preamble()` helper; store only preamble text (before first `###`) as context.
- **Files modified:** `src/ironspec/parsers/_specification.py`, `src/ironspec/parsers/speckit.py`
- **Commit:** `8f5f095`

**3. [Rule 1 - Bug] Provenance footer `---` parsed as constraint/scope item**
- **Found during:** Task 1 round-trip validation
- **Issue:** The IronSpec provenance footer (`---\n*IronSpec Provenance:...*`) uses `---` as a divider. The constraint and scope regex patterns matched through `\Z` (end of string), including the footer. The `---` line starts with `-`, so it was extracted as constraint `'--'` or scope item `'--'`.
- **Fix:** Add `\n---\s*\n` as an additional stop condition in all four regex patterns (extract_constraints in _technical_plan.py and _constitution.py, extract_scope in _specification.py).
- **Files modified:** `src/ironspec/parsers/_technical_plan.py`, `src/ironspec/parsers/_constitution.py`, `src/ironspec/parsers/_specification.py`
- **Commit:** `8f5f095`

**4. [Rule 1 - Bug] Orphan task position change caused task ID mismatch on re-parse**
- **Found during:** Task 1 round-trip validation (multi-feature fixture)
- **Issue:** Parser assigns task IDs by sequential position in tasks.md (`task-001`, `task-002`, ...). Orphan tasks appear before the first `## Feature` heading (position 1, 2). Emitter put orphans in `## Unassigned Tasks` at the END of tasks.md. Re-parse: Feature 1 tasks now come first and get IDs 001, 002 (originally orphan IDs). Comparison by ID fails.
- **Fix:** Emit orphan tasks BEFORE feature sections in tasks.md (move `## Unassigned Tasks` section to the top).
- **Files modified:** `src/ironspec/emitters/_tasks.py`
- **Commit:** `8f5f095`

## Known Stubs

None.

## Threat Flags

None. Fixtures contain only synthetic test data, committed to repo, version-controlled. No external network calls in tests.

## Self-Check: PASSED

- tests/test_speckit_roundtrip.py: FOUND
- tests/fixtures/speckit/full-project/.specify/specification.md: FOUND
- tests/fixtures/speckit/minimal/.specify/specification.md: FOUND
- tests/fixtures/speckit/multi-feature/.specify/specification.md: FOUND
- tests/fixtures/speckit/missing-optional/.specify/specification.md: FOUND
- tests/fixtures/speckit/edge-cases/.specify/specification.md: FOUND
- Commit 8f5f095: FOUND
- Commit 37372bf: FOUND
- 16/16 round-trip tests: PASS
- All 5 Gate 2 fixtures: PASS (zero unexplained diffs)

---
*Phase: 04-speckit-parser-emitter*
*Completed: 2026-04-19*
