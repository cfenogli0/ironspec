---
phase: 03-gsd-parser-emitter
plan: 05
subsystem: parsers, emitters, testing
tags: [gsd, round-trip, gate-2, xml-escaping, bug-fix, angle-brackets]

# Dependency graph
requires:
  - plan: 03-02
    provides: PLAN.md parsing with XML task extraction
  - plan: 03-03
    provides: GSD emitter with ROADMAP and PLAN reconstruction
  - plan: 03-04
    provides: Round-trip test harness with field-by-field diff
provides:
  - XML task extraction resilient to bare angle brackets in content
  - Per-file SUMMARY routing preserving original filenames through round-trip
  - Strict Gate 2 requiring report.passed == True (zero unexplained diffs)
  - EmitResult warnings propagated to round-trip explanation matching
affects: [04-speckit-parser, 04-speckit-emitter]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Line-by-line XML escape: known tags at line-start preserved, all other < > & escaped"
    - "Task block regex requires </task> at line-start to avoid false matches in content text"
    - "Emitter puts closing tags on own line for multiline elements (files, read_first, automated)"
    - "EmitResult warnings propagated to compare_nodes for cross-cutting explanation matching"
    - "acceptance_criteria normalized to (description.strip(), verifiable) tuples for comparison"

key-files:
  created: []
  modified:
    - src/ironspec/parsers/_plan.py
    - src/ironspec/emitters/gsd.py
    - src/ironspec/emitters/_plan.py
    - src/ironspec/testing/round_trip.py
    - tests/test_gsd_parser.py
    - tests/test_gsd_roundtrip.py

key-decisions:
  - "Known GSD XML tags restricted to task-block child elements; opening tags matched only at line-start to avoid treating content references like '<task>' in documentation as real tags"
  - "TaskNode.goal set to empty string for all GSD tasks since GSD has no separate goal concept; the <name> element maps to title, not goal"
  - "Emitter uses ctx.source_file for auxiliary file routing instead of source_type-to-filename mapping, preserving per-plan SUMMARY filenames and REVIEW.md"
  - "SpecNode acceptance_criteria truncation (phases without directories) produces an explained emit_warning rather than silently dropping criteria"
  - "Gate 2 changed from threshold-based (field_diffs <= node_count) to strict (report.passed == True)"

patterns-established:
  - "Closing tags on own line for multiline XML elements ensures parser's line-start heuristic works on re-parse"
  - "EmitResult-level warnings available to round-trip comparison via emit_result_warnings parameter"

requirements-completed: [PARS-01, EMIT-01, TRIP-01, TRIP-03, TRIP-05]

# Metrics
duration: 12min
completed: 2026-04-17
---

# Phase 3 Plan 05: Round-Trip Bug Fixes and Gate 2 Tightening Summary

**Fixed 6 confirmed round-trip bugs (XML angle brackets, SUMMARY aggregation, task goal leakage, REVIEW routing, acceptance_criteria normalization, Gate 2 threshold) achieving zero unexplained diffs on real .planning/ directory with strict Gate 2 assertion.**

## Performance

- **Started:** 2026-04-17T21:53:38Z
- **Completed:** 2026-04-17T23:55:00Z
- **Duration:** ~12 min effective (iterative debugging of edge cases)
- **Tasks:** 2 (both TDD)
- **Files modified:** 6

## Accomplishments

- `_escape_bare_angles()` processes task blocks line-by-line, preserving known XML tags at line-start and escaping all other `< > &` in content text
- `_TASK_RE` regex requires `</task>` at line-start to prevent false block boundary matches in documentation content
- Emitter uses `ctx.source_file` for auxiliary file routing, preserving per-plan SUMMARY filenames (01-01-SUMMARY.md not 01-SUMMARY.md) and REVIEW.md
- TaskNode.goal set to `""` for all GSD tasks (was incorrectly copying from task name)
- Emitter writes multiline elements (files, read_first, automated) with closing tags on own lines
- `_normalize_criteria()` in round-trip harness strips whitespace from criterion descriptions before comparison
- EmitResult warnings propagated to `compare_nodes()` for explanation matching
- Gate 2 `_assert_gate2` requires `report.passed == True` (was `len(field_diffs) <= node_count_original`)
- Round-trip on this project's real .planning/ returns `passed=True, unexplained=0`
- 0 malformed tasks (was 20) when parsing this project's 18+ real task blocks
- All 56 tests pass (32 parser + 24 round-trip)

## Task Commits

Each task used TDD (RED then GREEN):

1. **Task 1 RED: failing tests for angle bracket handling** - `af0bfb3` (test)
2. **Task 1 GREEN: _escape_bare_angles and _TASK_RE line-start fix** - `8922a79` (feat)
3. **Task 2 RED: failing tests for Bug 2-6 and strict Gate 2** - `be9fb37` (test)
4. **Task 2 GREEN: all 5 round-trip bugs fixed, Gate 2 tightened** - `5f59f7e` (feat)

## Files Modified

- `src/ironspec/parsers/_plan.py` - Added `_escape_bare_angles()`, `_KNOWN_TAGS`, fixed `_TASK_RE` for line-start `</task>`, changed `goal=td.get("name")` to `goal=""`
- `src/ironspec/emitters/gsd.py` - Auxiliary file routing uses `ctx.source_file` for filename; acceptance_criteria truncation emit_warning added
- `src/ironspec/emitters/_plan.py` - Multiline elements (files, read_first, automated) emit closing tags on own lines
- `src/ironspec/testing/round_trip.py` - Added `_normalize_criteria()`, `emit_result_warnings` parameter to `compare_nodes()`, EmitResult capture in `round_trip_test()`
- `tests/test_gsd_parser.py` - 5 new tests: bare angle brackets, generics, genuinely malformed, real plan, no malformed in project
- `tests/test_gsd_roundtrip.py` - 3 new tests: per-plan SUMMARY preserved, task goal empty, real project passed; Gate 2 assertion tightened

## Decisions Made

- Known XML tags restricted to direct children of `<task>` blocks (name, files, read_first, behavior, action, verify, automated, acceptance_criteria, done). Opening tags matched only at line-start; this prevents content text like "extract `<task>` blocks" from being treated as real tags.
- TaskNode.goal set to empty string for all GSD tasks. The `<name>` element maps to `title`, not `goal`. Previously goal was set from name, causing a diff only for malformed tasks (where goal="" on first parse but goal="Malformed Task N" on re-parse after emission).
- Emitter uses `ctx.source_file` (original filename from parser) for auxiliary file routing. This preserves per-plan SUMMARY filenames and REVIEW.md through round-trip without needing a source_type-to-filename mapping.
- SpecNode acceptance_criteria truncation (criteria from phases 4-7 that don't have directories) produces an explained `gsd.acceptance_criteria_truncated` emit_warning rather than an unexplained diff.
- Gate 2 changed from a generous threshold (`field_diffs <= node_count_original`, which allowed 58 diffs on a 58-node project) to strict (`report.passed == True`, zero unexplained diffs).

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Task block boundary regex matched content </task>**
- **Found during:** Task 1 GREEN phase
- **Issue:** `_TASK_RE` regex `<task\b[^>]*>.*?</task>` matched `</task>` appearing in documentation text (e.g., regex patterns) as the block boundary, cutting tasks short
- **Fix:** Changed `_TASK_RE` to require `</task>` at line-start: `<task\b[^>]*>.*?^[ \t]*</task>` with `re.MULTILINE`
- **Files modified:** src/ironspec/parsers/_plan.py

**2. [Rule 1 - Bug] Emitter multiline elements had closing tags on content lines**
- **Found during:** Task 2 GREEN phase
- **Issue:** Emitter wrote `<read_first>{content}</read_first>` on one line; when content was multiline, `</read_first>` ended up mid-line and parser's line-start heuristic couldn't find it
- **Fix:** Changed emitter to write opening tag, content, and closing tag on separate lines for files, read_first, and automated elements
- **Files modified:** src/ironspec/emitters/_plan.py

**3. [Rule 2 - Missing] EmitResult warnings not available to round-trip comparison**
- **Found during:** Task 2 GREEN phase
- **Issue:** `compare_nodes()` only checked node-level warnings, not EmitResult-level warnings; the SpecNode acceptance_criteria truncation warning was in the EmitResult but not accessible to explanation matching
- **Fix:** `round_trip_test()` captures EmitResult and passes its warnings to `compare_nodes()` via new `emit_result_warnings` parameter
- **Files modified:** src/ironspec/testing/round_trip.py

## Self-Check: PASSED

Verification performed:

- `python -m pytest tests/ -x -v` - 56 passed
- `python -c "...round_trip_test..."` - passed=True, unexplained=0
- `python -c "...parse_gsd_project..."` - malformed=0
- All 4 commits verified: af0bfb3, 8922a79, be9fb37, 5f59f7e
- All 6 modified files exist
- No stubs found in modified files

---
*Phase: 03-gsd-parser-emitter*
*Completed: 2026-04-17*
