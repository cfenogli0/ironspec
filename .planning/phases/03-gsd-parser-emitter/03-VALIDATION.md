---
phase: 3
slug: gsd-parser-emitter
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-02
---

# Phase 3 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | pyproject.toml |
| **Quick run command** | `python -m pytest tests/ -x -q` |
| **Full suite command** | `python -m pytest tests/ -v` |
| **Estimated runtime** | ~15 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/ -x -q`
- **After every plan wave:** Run `python -m pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 15 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 03-01-01 | 01 | 1 | PARS-01 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-02 | 01 | 1 | PARS-03 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-03 | 01 | 1 | PARS-04 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-04 | 01 | 1 | PARS-05 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-05 | 01 | 1 | PARS-06 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-06 | 01 | 1 | PARS-07 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-07 | 01 | 1 | PARS-08 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-01-08 | 01 | 1 | PARS-09 | unit | `pytest tests/test_gsd_parser.py` | ❌ W0 | ⬜ pending |
| 03-02-01 | 02 | 2 | EMIT-01 | unit | `pytest tests/test_gsd_emitter.py` | ❌ W0 | ⬜ pending |
| 03-02-02 | 02 | 2 | EMIT-03 | unit | `pytest tests/test_gsd_emitter.py` | ❌ W0 | ⬜ pending |
| 03-02-03 | 02 | 2 | EMIT-04 | unit | `pytest tests/test_gsd_emitter.py` | ❌ W0 | ⬜ pending |
| 03-02-04 | 02 | 2 | EMIT-05 | unit | `pytest tests/test_gsd_emitter.py` | ❌ W0 | ⬜ pending |
| 03-02-05 | 02 | 2 | EMIT-06 | unit | `pytest tests/test_gsd_emitter.py` | ❌ W0 | ⬜ pending |
| 03-03-01 | 03 | 3 | TRIP-01 | integration | `pytest tests/test_gsd_roundtrip.py` | ❌ W0 | ⬜ pending |
| 03-03-02 | 03 | 3 | TRIP-03 | integration | `pytest tests/test_gsd_roundtrip.py` | ❌ W0 | ⬜ pending |
| 03-03-03 | 03 | 3 | TRIP-05 | integration | `pytest tests/test_gsd_roundtrip.py` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_gsd_parser.py` — stubs for PARS-01 through PARS-09
- [ ] `tests/test_gsd_emitter.py` — stubs for EMIT-01 through EMIT-06
- [ ] `tests/test_gsd_roundtrip.py` — stubs for TRIP-01, TRIP-03, TRIP-05
- [ ] `tests/conftest.py` — extend with GSD parser/emitter fixtures (sample .planning/ trees)

*Existing pytest infrastructure covers framework install.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Gate 2 on 5 real external specs | TRIP-05 | Requires sourcing/downloading real GSD repos | Clone repos, run round-trip harness, inspect diff report |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 15s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
