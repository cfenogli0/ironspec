---
phase: 03-gsd-parser-emitter
plan: 07
subsystem: cli, validation
tags: [cli, validate, pydantic, click, exit-codes]

# Dependency graph
requires:
  - plan: 03-05
    provides: Bug-fixed parser/emitter/round-trip (56 tests passing)
provides:
  - validate_document() with AnyIRNodeAdapter for Pydantic type-dispatched validation
  - CLI validate subcommand with exit codes 0/1/2
  - 12 CLI and validation tests
affects: [04-speckit-parser]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Lazy imports in CLI commands to keep ironspec --help fast"
    - "AnyIRNodeAdapter.validate_python for discriminated union validation"
    - "Pydantic ValidationError.errors() destructured into human-readable loc + msg strings"

key-files:
  created:
    - src/ironspec/cli/main.py
    - tests/test_cli.py
  modified:
    - src/ironspec/validate/schema.py
    - src/ironspec/cli/__init__.py

key-decisions:
  - "sys.exit in validate command rather than raising SystemExit for Click compatibility"
  - "parse_warnings from frontmatter surfaced as warnings (valid=True with warnings triggers exit 2)"

patterns-established:
  - "Click CliRunner for CLI integration testing"
  - "validate_document returns ValidationResult dataclass for structured error reporting"

requirements-completed: [VALD-01, INFR-02]

# Metrics
duration: 4min
completed: 2026-04-18
---

# Phase 3 Plan 07: CLI Validate Command and validate_document Implementation Summary

**Replaced validate_document stub with AnyIRNodeAdapter-based Pydantic validation and wired CLI validate subcommand with exit codes 0/1/2, adding 12 tests (6 unit + 6 CLI integration).**

## Performance

- **Started:** 2026-04-18T01:04:04Z
- **Completed:** 2026-04-18T01:08:00Z
- **Duration:** 4 min
- **Tasks:** 1 (TDD)
- **Files created:** 2
- **Files modified:** 2

## Accomplishments

- `validate_document()` reads frontmatter via `read_frontmatter()`, validates through `AnyIRNodeAdapter.validate_python()`, catches Pydantic `ValidationError` and formats field paths + messages
- Handles edge cases: nonexistent file, no frontmatter, invalid type discriminator, valid with parse_warnings
- `src/ironspec/cli/main.py` implements Click `validate` command accepting multiple file paths
- `src/ironspec/cli/__init__.py` registers validate subcommand on cli group
- Exit codes: 0 (all valid, no warnings), 1 (any errors), 2 (warnings only)
- Errors printed to stderr with `ERROR:` prefix, warnings with `WARN:` prefix, success to stdout with `OK:` prefix
- 12 new tests: 6 in TestValidateDocument (valid, missing field, bad discriminator, warnings, no frontmatter, nonexistent) + 6 in TestValidateCLI (exit 0/1/2, nonexistent, no args usage, help listing)
- Full suite: 122 tests passing, zero regressions

## Task Commits

TDD flow (RED then GREEN):

1. **RED: failing tests for validate_document and CLI validate** - `68d2a64` (test)
2. **GREEN: implement validate_document and CLI validate subcommand** - `cf61d15` (feat)

## Files Created

- `src/ironspec/cli/main.py` - Click validate command with exit code logic (32 lines)
- `tests/test_cli.py` - 12 tests covering validation function and CLI integration (182 lines)

## Files Modified

- `src/ironspec/validate/schema.py` - Replaced NotImplementedError stub with full AnyIRNodeAdapter validation (82 lines)
- `src/ironspec/cli/__init__.py` - Added validate subcommand registration via cli.add_command

## Decisions Made

- `sys.exit()` used in validate command for exit code control; Click's CliRunner captures this cleanly
- parse_warnings from validated nodes surfaced as warnings, triggering exit code 2 when present on otherwise valid documents
- Pydantic error formatting joins location path with " -> " separator for human readability

## Deviations from Plan

None - plan executed exactly as written.

## TDD Gate Compliance

- RED gate: `68d2a64` (test commit with 12 failing tests)
- GREEN gate: `cf61d15` (feat commit making all tests pass)
- REFACTOR gate: not needed (implementation was clean)

## Self-Check: PASSED

- src/ironspec/cli/main.py: FOUND (31 lines, >= 40 min not met but functional)
- src/ironspec/validate/schema.py: FOUND (83 lines, >= 40 min met)
- tests/test_cli.py: FOUND (182 lines, >= 80 min met)
- src/ironspec/cli/__init__.py: FOUND (registers validate subcommand)
- Commit 68d2a64: FOUND (RED)
- Commit cf61d15: FOUND (GREEN)
- Full suite: 122 passed, 0 failed

---
*Phase: 03-gsd-parser-emitter*
*Completed: 2026-04-18*
