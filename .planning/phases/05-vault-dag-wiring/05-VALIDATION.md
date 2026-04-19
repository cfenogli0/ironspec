---
phase: 5
slug: vault-dag-wiring
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-04-18
---

# Phase 5 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 7.x |
| **Config file** | pyproject.toml |
| **Quick run command** | `python -m pytest tests/ -x -q --tb=short` |
| **Full suite command** | `python -m pytest tests/ -v --tb=long` |
| **Estimated runtime** | ~15 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/ -x -q --tb=short`
- **After every plan wave:** Run `python -m pytest tests/ -v --tb=long`
- **Before `/gsd-verify-work`:** Full suite must be green
- **Max feedback latency:** 15 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| TBD | TBD | TBD | VALT-01 | — | N/A | unit | `python -m pytest tests/test_vault.py -k path` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-02 | — | N/A | unit | `python -m pytest tests/test_vault.py -k wikilink` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-03 | — | N/A | unit | `python -m pytest tests/test_vault.py -k stub` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-04 | — | N/A | boundary escape prevented | unit | `python -m pytest tests/test_vault.py -k boundary` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-05 | — | N/A | integration | `python -m pytest tests/test_vault.py -k dataview` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-06 | — | N/A | unit | `python -m pytest tests/test_vault.py -k provenance` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-07 | — | N/A | unit | `python -m pytest tests/test_vault.py -k idempotent` | ❌ W0 | ⬜ pending |
| TBD | TBD | TBD | VALT-08 | — | N/A | unit | `python -m pytest tests/test_vault.py -k warning_report` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_vault.py` — stubs for VALT-01 through VALT-08
- [ ] `tests/conftest.py` — shared fixtures (vault temp dir, sample IR nodes)

*Existing pytest infrastructure covers framework needs.*

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Dataview queries return correct results in Obsidian | VALT-05 | Requires live Obsidian app | Open test vault in Obsidian, run each query from queries/dataview-queries.md |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 15s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
