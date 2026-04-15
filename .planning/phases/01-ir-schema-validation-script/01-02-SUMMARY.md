---
phase: 01-ir-schema-validation-script
plan: 02
subsystem: validation
tags: [coverage-analysis, yaml-frontmatter, extension-threshold, constitution-observations, argparse-cli]

# Dependency graph
requires:
  - phase: 01-01
    provides: SCHEMA_FIELDS dict (27 fields), pytest fixtures, 5 test specs
provides:
  - Standalone validation script (scripts/validate_coverage.py) with 10 public functions
  - 16 passing validation tests covering parsing, classification, thresholds, constitution obs, formatting
  - Single-file and batch analysis modes with terminal table and markdown report output
  - Extension promotion candidate detection at >30% threshold
  - Constitution observation recording without verdict (D-09 compliant)
affects: [01-03-PLAN]

# Tech tracking
tech-stack:
  added: [pyyaml, argparse, collections.Counter]
  patterns: [classify-then-summarize, extension-frequency-aggregation, constitution-data-gathering-only]

key-files:
  created:
    - scripts/validate_coverage.py
    - tests/test_validate_coverage.py
  modified:
    - .gitignore

key-decisions:
  - "SCHEMA_FIELDS dict copied into validate_coverage.py (not imported from test module) to keep script standalone per D-04"
  - "Extension threshold detection uses extensions.data sub-keys for frequency counting, not the extensions dict itself"
  - "Constitution observations populate structured observations dict with preserved/lost/complexity fields for Phase 2 decision"
  - "Generated reports (test-specs/reports/) added to .gitignore as they are runtime output"

patterns-established:
  - "classify-then-summarize: classify_fields produces per-field dicts, coverage_summary aggregates counts"
  - "Extension frequency: Counter across specs with configurable threshold parameter"
  - "Constitution observation structure: spec_id, source_tool, has_constitution, governed_by_ids, constraints_after_flattening, observations"
  - "CLI pattern: positional path + --batch + --report flags (D-05, D-06)"

requirements-completed: [VALD-02, VALD-03, VALD-04, SCHM-06]

# Metrics
duration: 5min
completed: 2026-03-27
---

# Phase 1 Plan 02: Validation Script Implementation Summary

**Coverage validation script with field classification, >30% extension threshold detection, constitution observation recording, and terminal/markdown output modes**

## Performance

- **Duration:** 5 min
- **Started:** 2026-03-27T19:21:43Z
- **Completed:** 2026-03-27T19:26:36Z
- **Tasks:** 2
- **Files modified:** 3

## Accomplishments
- 16 TDD tests written and passing: parsing (2), classification (4), coverage summary (2), extension threshold (2), constitution observations (2), batch/single mode (2), output formatting (2)
- Validation script (645 lines) with 10 public functions covering the full analysis pipeline
- Batch mode on 5 existing test specs identifies 3 extension promotion candidates: plans_count (60%), phase_number (60%), roadmap_position (60%)
- Constitution observations correctly detect SpecKit spec governance (governed_by -> const-speckit-project-001) and GSD specs without governance
- Terminal table output shows field-level coverage; markdown report generates full coverage-summary.md

## Task Commits

Each task was committed atomically:

1. **Task 1: Validation script tests (Red phase)** - `9bb1d7c` (test)
2. **Task 2: Implement validation script (Green phase)** - `f9dc6df` (feat)

## Files Created/Modified
- `scripts/validate_coverage.py` - Standalone validation script with parsing, classification, thresholds, constitution obs, batch/single modes, terminal table + markdown report
- `tests/test_validate_coverage.py` - 16 tests covering all validation functionality
- `.gitignore` - Added test-specs/reports/ (generated output)

## Decisions Made
- Copied SCHEMA_FIELDS into the script rather than importing from test module. The script must be standalone (D-04) and not depend on the test suite.
- Extension sub-keys come from `extensions.data` (not the top-level extensions dict which also has `tool`). This matches the actual test spec structure where tool-specific data lives under `data`.
- Constitution observations populate all three observation fields (preserved, lost, complexity) even for non-constitution specs (as N/A), keeping the structure consistent for downstream aggregation.
- Reports directory is gitignored because reports are generated runtime output, not source artifacts.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None.

## Known Stubs
None. All functions are fully implemented and tested.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Validation script is ready for Plan 03 Gate 1 execution: `python3 scripts/validate_coverage.py --batch test-specs/` runs on all specs
- Batch mode already surfaces 3 extension promotion candidates from the initial 5 specs (plans_count, phase_number, roadmap_position at 60%)
- Constitution observation data captured for 1 SpecKit spec (speckit-template-feature-001) and 3 GSD specs (no governance) -- Plan 03 will add 5 more specs
- Terminal table output verified against real spec data; ready for Gate 1 translation workflow

## Self-Check: PASSED

- scripts/validate_coverage.py: FOUND
- tests/test_validate_coverage.py: FOUND
- Commit 9bb1d7c: FOUND
- Commit f9dc6df: FOUND
- 24 pytest tests passing (8 schema + 16 validation)
- Single-spec mode exits 0 with terminal table
- Batch mode exits 0 with 5-spec summary

---
*Phase: 01-ir-schema-validation-script*
*Completed: 2026-03-27*
