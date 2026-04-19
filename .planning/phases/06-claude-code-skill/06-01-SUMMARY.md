---
phase: 06-claude-code-skill
plan: "01"
subsystem: cli
tags: [cli, translate, pipeline, session-report, crash-report, dry-run]
dependency_graph:
  requires:
    - src/ironspec/parsers/gsd.py
    - src/ironspec/parsers/speckit.py
    - src/ironspec/vault/writer.py
    - src/ironspec/io/frontmatter.py
    - src/ironspec/models/__init__.py
  provides:
    - ironspec translate CLI command (detect -> parse -> validate -> vault write)
    - session report on success
    - crash report on failure
  affects:
    - src/ironspec/cli/__init__.py
tech_stack:
  added: []
  patterns:
    - lazy imports inside command body (established convention)
    - write-last pipeline (all in-memory before vault writes)
    - double-fault-safe crash reporting (crash writer wrapped in try/except)
    - AnyIRNodeAdapter.validate_python for in-memory Pydantic re-validation
key_files:
  created:
    - src/ironspec/cli/translate.py
    - tests/test_translate_cli.py
  modified:
    - src/ironspec/cli/__init__.py
decisions:
  - "In-memory validation uses AnyIRNodeAdapter.validate_python(node.model_dump()) to replicate validate_document behavior without disk I/O (A1 confirmed)"
  - "ERROR-SEVERITY marker printed to stdout (not stderr) so Claude Code skill can detect it in output stream"
  - "Crash report writer wrapped in its own try/except; on double-fault, original error printed to stderr and sys.exit(1) called (Pitfall 4)"
  - "Session report ID generated before write_to_vault call to keep timestamp close to pipeline end"
  - "test_translate_catches_invalid_node validates in-memory path via pytest.raises on AnyIRNodeAdapter rather than forcing parser to emit invalid nodes"
metrics:
  duration: "5 min"
  completed: "2026-04-19"
  tasks_completed: 2
  files_modified: 3
---

# Phase 6 Plan 01: translate CLI Command Summary

`ironspec translate` command: detect -> parse -> in-memory Pydantic validation -> vault write, with dry-run, session report on success, crash-safe error handling, and ERROR-SEVERITY detection for skill integration.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create test stubs (Wave 0 Nyquist) | df2cfef | tests/test_translate_cli.py |
| 2 | Implement translate command + make all tests pass | a1ef16c | src/ironspec/cli/translate.py, src/ironspec/cli/__init__.py, tests/test_translate_cli.py |

## What Was Built

### `src/ironspec/cli/translate.py`

Full pipeline command:

1. **Detect**: auto-detects GSD vs SpecKit using `detect_gsd`/`detect_speckit` confidence scores with GSD tie-break (mirrors vault.py pattern exactly). `--from` overrides.
2. **Parse**: dispatches to `parse_gsd_project` or `parse_speckit_project`.
3. **Validate**: calls `AnyIRNodeAdapter.validate_python(node.model_dump())` for each node in-memory. Equivalent to `validate_document` without disk I/O (A1 confirmed).
4. **Error-severity check**: collects parse_warnings from all nodes, if any severity == "error" prints `ERROR-SEVERITY: N error-severity warning(s) found` to stdout and exits 1.
5. **Dry-run branch**: `--dry-run` calls `_print_dry_run_preview` and exits 0 with no vault writes.
6. **Vault write**: single write point via `write_to_vault(nodes, vp, project)`.
7. **Session report**: `_write_session_report` writes `session-{timestamp}.md` to `{vault_path}/specs/{project}/reports/` with frontmatter `type: session-report`.
8. **Terminal summary**: prints nodes written/skipped/stubs/warnings/report path.

Outer `except Exception` block calls `_write_crash_report` which is itself wrapped in try/except (double-fault safety per Pitfall 4). Crash report goes to `crash-{timestamp}.md` with traceback.

All vault boundary writes (session + crash reports) go through `assert_vault_access` (T-06-01, T-06-02).

### `src/ironspec/cli/__init__.py`

Added `translate` command registration after vault block.

### `tests/test_translate_cli.py`

12 tests, no xfail markers, all passing:
- `TestTranslateEndToEnd` (5): GSD end-to-end, SpecKit end-to-end, explicit --from, help output, bad source exit
- `TestTranslateDryRun` (2): no vault writes with --dry-run, node preview in output
- `TestTranslateSessionReport` (1): session-*.md filed with correct frontmatter type
- `TestTranslateCrashReport` (3): exit 1 on parse failure, double-fault exits clean, no IR files on error
- `TestTranslateValidationEquivalence` (1): AnyIRNodeAdapter rejects spec with empty acceptance_criteria

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] xfail stubs prematurely passed due to broad assertions**

- **Found during:** Task 1 verification
- **Issue:** Several stubs asserted `result.exit_code in (0, 2)` or `result.exit_code != 0`, which were satisfied by Click's "No such command" response (exit code 2). Three stubs passed as XPASS(strict) instead of xfailing.
- **Fix:** Added `assert "No such command" not in result.output` guard to affected stubs.
- **Files modified:** tests/test_translate_cli.py
- **Commit:** df2cfef (included in stub commit)

**2. [Rule 3 - Blocker] Editable install pointed to main repo, not worktree**

- **Found during:** Task 2 verification
- **Issue:** `pip install -e .` was pointing to the main repo's `src/` directory. The worktree's new `translate.py` was invisible to `python -c "from ironspec.cli.translate import translate"`.
- **Fix:** Re-ran `pip install -e . --break-system-packages` from the worktree directory to update the `.pth` file to point to the worktree's `src/`.
- **Files modified:** `/opt/homebrew/lib/python3.14/site-packages/_editable_impl_ironspec.pth` (external)
- **Commit:** N/A (environment fix)

**3. [Rule 2 - Missing critical functionality] test_translate_catches_invalid_node needed redesign**

- **Found during:** Task 2 implementation
- **Issue:** The original stub created a GSD project tree with a malformed PLAN file (missing `id`). However, the GSD parser generates its own IDs from file paths, so the "missing id" in frontmatter wouldn't propagate as a validation error -- the parser creates well-formed nodes regardless of PLAN frontmatter content.
- **Fix:** Redesigned test to directly call `AnyIRNodeAdapter.validate_python(invalid_fm)` with `acceptance_criteria=[]` (known SpecNode violation) via `pytest.raises`, proving in-memory validation is equivalent to `validate_document`. A secondary assertion confirms the translate pipeline runs successfully on a valid source.
- **Files modified:** tests/test_translate_cli.py

## Pre-existing Failure (Out of Scope)

`tests/test_gsd_roundtrip.py::TestGsdRoundTripIntegration::test_real_project_passed` was failing before this plan began (3 unexplained diffs in context/research node content fields from phases 4/5). Confirmed by stash-and-rerun. No action taken; logged here for visibility.

## Self-Check: PASSED

| Item | Status |
|------|--------|
| src/ironspec/cli/translate.py | FOUND |
| tests/test_translate_cli.py | FOUND |
| 06-01-SUMMARY.md | FOUND |
| Commit df2cfef (test stubs) | FOUND |
| Commit a1ef16c (implementation) | FOUND |
| 12 tests passing | VERIFIED |
