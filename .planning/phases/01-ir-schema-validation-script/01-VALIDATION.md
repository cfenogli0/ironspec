---
phase: 1
slug: ir-schema-validation-script
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-27
---

# Phase 1 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.0.2 |
| **Config file** | none — Wave 0 installs |
| **Quick run command** | `pytest tests/test_validate_coverage.py -x` |
| **Full suite command** | `pytest tests/ -x` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `pytest tests/ -x`
- **After every plan wave:** Run `pytest tests/ -x`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 01-01-01 | 01 | 1 | SCHM-01 | unit | `pytest tests/test_schema_fields.py -x` | ❌ W0 | ⬜ pending |
| 01-01-02 | 01 | 1 | SCHM-05 | unit | `pytest tests/test_schema_fields.py::test_constitution_type -x` | ❌ W0 | ⬜ pending |
| 01-01-03 | 01 | 1 | SCHM-06 | unit | `pytest tests/test_validate_coverage.py::test_extension_threshold -x` | ❌ W0 | ⬜ pending |
| 01-02-01 | 02 | 2 | VALD-02 | unit | `pytest tests/test_validate_coverage.py::test_coverage_report -x` | ❌ W0 | ⬜ pending |
| 01-02-02 | 02 | 2 | VALD-03 | unit | `pytest tests/test_validate_coverage.py::test_extension_threshold -x` | ❌ W0 | ⬜ pending |
| 01-02-03 | 02 | 2 | VALD-04 | unit | `pytest tests/test_validate_coverage.py::test_constitution_observations -x` | ❌ W0 | ⬜ pending |
| 01-03-01 | 03 | 3 | VALD-05 | manual | Review `test-specs/reports/gate1-log.md` | N/A | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_validate_coverage.py` — stubs for VALD-02, VALD-03, VALD-04
- [ ] `tests/test_schema_fields.py` — stubs for SCHM-01, SCHM-05, SCHM-06
- [ ] `tests/conftest.py` — shared fixtures (sample IR documents, extension-heavy specs)
- [ ] `pyproject.toml` [tool.pytest.ini_options] — test config

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Gate 1: 10 specs translated, zero new field categories in final 3 | VALD-05 | Human judgment required for manual spec translation and field category assessment | Review `test-specs/reports/gate1-log.md` for new_fields_discovered=[] in specs 8-10 |

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
