---
phase: 02-core-infrastructure
plan: 03
subsystem: cli, validation
tags: [click, pydantic, cli, validation, discriminated-union, typeadapter]

# Dependency graph
requires:
  - phase: 02-core-infrastructure/02-01
    provides: "Pydantic IR models (AnyIRNode discriminated union, 7 node types)"
  - phase: 02-core-infrastructure/02-02
    provides: "read_frontmatter() for loading IR documents from YAML frontmatter"
provides:
  - "ironspec validate CLI command with exit code semantics (0/1/2)"
  - "validate_document() Python API for programmatic validation"
  - "ValidationResult dataclass for structured error/warning reporting"
affects: [03-gsd-parser, 04-speckit-parser, vault-integration]

# Tech tracking
tech-stack:
  added: [click]
  patterns: [cli-group-with-subcommands, typeadapter-discriminated-union, lazy-imports-in-cli]

key-files:
  created:
    - src/ironspec/cli/main.py
    - tests/test_cli.py
  modified:
    - src/ironspec/validate/schema.py

key-decisions:
  - "TypeAdapter(AnyIRNode) over manual type dispatch for Pydantic validation"
  - "Lazy imports in CLI commands to keep ironspec --help fast"
  - "No translate/emit stubs per D-16 -- click group allows additive subcommands"

patterns-established:
  - "CLI subcommands: add new commands to cli group without modifying existing"
  - "validate_document() as Python API entry point for validation"
  - "Exit code contract: 0=valid, 1=errors, 2=warnings"

requirements-completed: [VALD-01, INFR-02]

# Metrics
duration: 2min
completed: 2026-03-30
---

# Phase 02 Plan 03: CLI Validate Command Wiring Summary

**Click CLI with validate subcommand bridging frontmatter I/O to Pydantic discriminated union via TypeAdapter, exit codes 0/1/2**

## Performance

- **Duration:** 2 min
- **Started:** 2026-03-30T16:57:30Z
- **Completed:** 2026-03-30T16:59:41Z
- **Tasks:** 1 (TDD: RED + GREEN)
- **Files modified:** 3

## Accomplishments
- validate_document() replaces stub with full Pydantic validation via TypeAdapter(AnyIRNode)
- CLI `ironspec validate <file>` exits 0 (valid), 1 (errors), 2 (warnings only)
- 15 new tests: 5 unit tests for validate_document, 10 CLI integration tests via CliRunner
- Full test suite green: 88 tests (73 existing + 15 new)

## Task Commits

Each task was committed atomically:

1. **Task 1 RED: Failing tests** - `b393f99` (test)
2. **Task 1 GREEN: Implementation** - `8573c64` (feat)

**Plan metadata:** (pending)

_TDD task: RED commit has failing tests, GREEN commit has implementation._

## Files Created/Modified
- `src/ironspec/validate/schema.py` - validate_document() with TypeAdapter, ValidationResult dataclass
- `src/ironspec/cli/main.py` - Click CLI group with validate subcommand, exit code logic
- `tests/test_cli.py` - 15 tests: unit (validate_document) + integration (CliRunner)

## Decisions Made
- TypeAdapter(AnyIRNode) used for discriminated union validation (cleaner than manual type dispatch, single adapter instance reused)
- Lazy imports inside CLI command functions (read_frontmatter, validate_document) to keep `ironspec --help` responsive
- No stubs for translate/emit subcommands per D-16: Click's group pattern is additive, stubs add noise

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Known Stubs
None - all functionality is wired end-to-end.

## Next Phase Readiness
- CLI validate command complete and tested against real test-specs
- validate_document() available as Python API for Phase 3+ integration
- Phase 2 (core-infrastructure) is now fully complete: models, I/O, CLI all delivered
- Cross-field validators catch real issues (speckit specs with missing derived_from correctly error)

---
*Phase: 02-core-infrastructure*
*Completed: 2026-03-30*
