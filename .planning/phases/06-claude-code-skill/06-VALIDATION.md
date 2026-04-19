---
phase: 6
slug: claude-code-skill
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-19
---

# Phase 6 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | pyproject.toml |
| **Quick run command** | `python -m pytest tests/ -x -q --tb=short` |
| **Full suite command** | `python -m pytest tests/ -v` |
| **Estimated runtime** | ~15 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/ -x -q --tb=short`
- **After every plan wave:** Run `python -m pytest tests/ -v`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 15 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 06-01-01 | 01 | 1 | SKLL-03 | -- | ironspec translate --dry-run produces preview, no vault writes | integration | `python -m pytest tests/test_translate.py -k dry_run` | ❌ W0 | ⬜ pending |
| 06-01-02 | 01 | 1 | SKLL-02 | -- | ironspec translate runs full pipeline end-to-end | integration | `python -m pytest tests/test_translate.py -k end_to_end` | ❌ W0 | ⬜ pending |
| 06-02-01 | 02 | 2 | SKLL-04 | -- | Session report filed to vault after successful run | integration | `python -m pytest tests/test_translate.py -k session_report` | ❌ W0 | ⬜ pending |
| 06-02-02 | 02 | 2 | SKLL-05 | -- | Crash report filed on failure, no partial state | integration | `python -m pytest tests/test_translate.py -k crash_report` | ❌ W0 | ⬜ pending |
| 06-03-01 | 03 | 3 | SKLL-01 | -- | SKILL.md installable, skill runnable via /spec-translate | manual | N/A | N/A | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_translate.py` -- stubs for SKLL-02, SKLL-03, SKLL-04, SKLL-05
- [ ] Test fixtures: sample GSD and SpecKit project directories for end-to-end translate

*Existing pytest infrastructure covers framework requirements.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Skill installable in Claude Code | SKLL-01 | Requires Claude Code runtime | Copy SKILL.md to .claude/skills/spec-translate/, invoke /spec-translate in Claude Code |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 15s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
