---
phase: 06-claude-code-skill
plan: "02"
subsystem: skill
tags: [skill, claude-code, translate, smoke-test]
dependency_graph:
  requires:
    - src/ironspec/cli/translate.py
    - src/ironspec/io/frontmatter.py
  provides:
    - .claude/skills/spec-translate/SKILL.md (Claude Code skill entry point)
    - tests/test_skill.py (skill structure smoke tests)
  affects: []
tech_stack:
  added: []
  patterns:
    - Claude Code skill frontmatter (name, disable-model-invocation, allowed-tools)
    - $ARGUMENTS passthrough to Click CLI
    - ERROR-SEVERITY LLM escalation pattern
key_files:
  created:
    - .claude/skills/spec-translate/SKILL.md
    - tests/test_skill.py
  modified: []
decisions:
  - "disable-model-invocation: true keeps skill as thin dispatcher; LLM reasoning invoked only on ERROR-SEVERITY escalation (D-01)"
  - "allowed-tools: Bash(ironspec *) restricts pre-approved commands to ironspec CLI only (T-06-06)"
  - "$ARGUMENTS passthrough relies on Claude Code Bash tool quoting; Click validates all args downstream (T-06-05)"
metrics:
  duration: "4 min"
  completed: "2026-04-19"
  tasks_completed: 1
  checkpoint_auto_approved: 1
  files_modified: 2
---

# Phase 6 Plan 02: Claude Code Skill File Summary

Thin Claude Code skill wrapper for `ironspec translate` dispatching via Bash with `$ARGUMENTS` passthrough, `disable-model-invocation`, and ERROR-SEVERITY LLM escalation handling per D-01/D-02.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 | Create SKILL.md and skill smoke test | 1d8070f | .claude/skills/spec-translate/SKILL.md, tests/test_skill.py |
| 2 | checkpoint:human-verify | AUTO-APPROVED | N/A (--auto mode) |

## What Was Built

### `.claude/skills/spec-translate/SKILL.md`

Claude Code skill file at the correct install path for `/spec-translate` slash command registration. Frontmatter:

- `name: spec-translate` -- registers the slash command
- `disable-model-invocation: true` -- skill is a Bash dispatcher, not an LLM reasoning task by default
- `allowed-tools: Bash(ironspec *)` -- pre-approves all `ironspec` CLI calls without per-use confirmation
- `argument-hint` -- documents the argument signature for autocomplete

Body contains three steps:
1. Run `ironspec translate $ARGUMENTS --vault-path "${IRONSPEC_VAULT_PATH}"`
2. Handle ERROR-SEVERITY: read crash report, analyze warnings, re-run with corrections
3. Confirm results and surface warnings to user on exit code 2

### `tests/test_skill.py`

7 smoke tests in `TestSkillFile`:
- `test_skill_file_exists` -- path check
- `test_skill_frontmatter_has_name` -- `name == "spec-translate"`
- `test_skill_frontmatter_has_allowed_tools` -- `allowed-tools` contains `ironspec`
- `test_skill_frontmatter_disables_model_invocation` -- `disable-model-invocation is True`
- `test_skill_body_contains_translate_command` -- `ironspec translate` in body
- `test_skill_body_contains_arguments_passthrough` -- `$ARGUMENTS` in body
- `test_skill_body_contains_error_severity_handling` -- `ERROR-SEVERITY` in body

All 7 pass. Full suite (254 tests) passes with no regressions.

## Checkpoint: Auto-Approved

Task 2 was `type="checkpoint:human-verify"`. The orchestrator ran in `--auto` mode.

Per auto-mode policy: human-verify checkpoints are auto-approved. No user input was required.

Auto-approved: `.claude/skills/spec-translate/SKILL.md` installed and smoke tests green.

## Deviations from Plan

None -- plan executed exactly as written.

## Known Stubs

None -- the skill file is complete and wired to the CLI. No placeholder content.

## Threat Surface Scan

No new network endpoints, auth paths, or schema changes introduced. The SKILL.md file is a static Markdown document read by Claude Code at invocation time. Threats T-06-05 (argument injection) and T-06-06 (allowed-tools scope) were in the plan's threat model and are addressed:

- T-06-05: `$ARGUMENTS` expanded by Claude Code's Bash tool; Click validates downstream. No raw shell interpolation.
- T-06-06: `allowed-tools: Bash(ironspec *)` limits pre-approved execution to `ironspec` CLI only.

## Self-Check: PASSED

| Item | Status |
|------|--------|
| .claude/skills/spec-translate/SKILL.md | FOUND |
| tests/test_skill.py | FOUND |
| Commit 1d8070f | FOUND |
| 7 skill smoke tests passing | VERIFIED |
| 254 total tests passing | VERIFIED |
