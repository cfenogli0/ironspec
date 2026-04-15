---
phase: 2
slug: core-infrastructure
status: draft
nyquist_compliant: false
wave_0_complete: false
created: 2026-03-30
---

# Phase 2 — Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | pytest 9.0.2 |
| **Config file** | `pyproject.toml` [tool.pytest.ini_options] |
| **Quick run command** | `python -m pytest tests/ -x -q` |
| **Full suite command** | `python -m pytest tests/ -v` |
| **Estimated runtime** | ~5 seconds |

---

## Sampling Rate

- **After every task commit:** Run `python -m pytest tests/ -x -q`
- **After every plan wave:** Run `python -m pytest tests/ -v`
- **Before `/gsd:verify-work`:** Full suite must be green
- **Max feedback latency:** 5 seconds

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|-----------|-------------------|-------------|--------|
| 02-01-01 | 01 | 1 | INFR-01 | smoke | `pip install -e . && ironspec --help` | ❌ W0 | ⬜ pending |
| 02-01-02 | 01 | 1 | SCHM-02 | unit | `pytest tests/test_models.py -x` | ❌ W0 | ⬜ pending |
| 02-01-03 | 01 | 1 | SCHM-03 | unit | `pytest tests/test_models.py::test_cross_field_validators -x` | ❌ W0 | ⬜ pending |
| 02-01-04 | 01 | 1 | SCHM-04 | unit | `pytest tests/test_models.py::test_schema_version_compat -x` | ❌ W0 | ⬜ pending |
| 02-02-01 | 02 | 1 | INFR-04 | unit | `pytest tests/test_io.py -x` | ❌ W0 | ⬜ pending |
| 02-03-01 | 03 | 2 | VALD-01, INFR-02 | integration | `pytest tests/test_cli.py -x` | ❌ W0 | ⬜ pending |
| 02-03-02 | 03 | 2 | INFR-03 | unit | `pytest tests/test_no_llm_deps.py -x` | ❌ W0 | ⬜ pending |

*Status: ⬜ pending · ✅ green · ❌ red · ⚠️ flaky*

---

## Wave 0 Requirements

- [ ] `tests/test_models.py` — stubs for SCHM-02, SCHM-03, SCHM-04 (model validation, cross-field rules, schema version)
- [ ] `tests/test_io.py` — stubs for INFR-04 (frontmatter round-trip)
- [ ] `tests/test_cli.py` — stubs for VALD-01, INFR-02 (exit codes, subcommands)
- [ ] `tests/test_no_llm_deps.py` — stubs for INFR-03 (no LLM imports)
- [ ] Update `tests/conftest.py` — add fixtures for all 7 node types
- [ ] `pyproject.toml` — expand with project metadata, dependencies, and entry points

---

## Manual-Only Verifications

*All phase behaviors have automated verification.*

---

## Validation Sign-Off

- [ ] All tasks have `<automated>` verify or Wave 0 dependencies
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify
- [ ] Wave 0 covers all MISSING references
- [ ] No watch-mode flags
- [ ] Feedback latency < 5s
- [ ] `nyquist_compliant: true` set in frontmatter

**Approval:** pending
