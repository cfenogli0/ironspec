# Phase 7: Gate 3 Validation - Pattern Map

**Mapped:** 2026-04-19
**Files analyzed:** 6 new/modified files
**Analogs found:** 5 / 6

---

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `scripts/gate3_batch.py` | utility | batch / request-response | `tests/test_translate_cli.py` (subprocess invocation pattern) | partial |
| `tests/test_schema_version_bump.py` | test | request-response | `tests/test_models.py` | exact |
| `docs/loss-surface.md` | config/doc | N/A | `test-specs/reports/gate1-log.md` | role-match |
| `src/ironspec/models/base.py` | model | N/A (constant change) | itself | exact |
| `CHANGELOG.md` | doc | N/A | none | no analog |
| `.planning/phases/07-gate-3-validation/batch1-results.md` | doc | N/A | `test-specs/reports/gate1-log.md` | role-match |

---

## Pattern Assignments

### `scripts/gate3_batch.py` (utility, batch)

**Analog:** `tests/test_translate_cli.py`

There is no existing batch execution script in `scripts/`. The closest structural analog is the CliRunner invocation pattern in `tests/test_translate_cli.py` -- but the batch script uses `subprocess` instead of Click's test runner (because it runs as a standalone script, not inside pytest).

**Imports pattern** -- modeled on research Pattern 1 (illustrative, not from an existing script):
```python
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path
```

**Core subprocess invocation pattern** (from `tests/test_translate_cli.py` lines 28-34 -- CliRunner equivalent logic translated to subprocess):
```python
# CliRunner analog used in tests -- reference for args structure:
result = runner.invoke(
    cli,
    ["translate", str(gsd_project_tree), "--vault-path", vault_path, "--project", "test-proj"],
)
assert result.exit_code in (0, 2)
```

The batch script should mirror this arg structure using subprocess:
```python
def run_spec(spec_path: Path, vault_tmp: Path) -> dict:
    result = subprocess.run(
        ["uv", "run", "ironspec", "translate", "--dry-run",
         str(spec_path), "--vault-path", str(vault_tmp), "--project", "gate3"],
        capture_output=True, text=True
    )
    return {
        "path": str(spec_path),
        "exit_code": result.returncode,
        "stdout": result.stdout,
        "stderr": result.stderr,
    }
```

**New-pattern detection pattern** (D-06 -- parameterized codes are not new patterns):
```python
import re

BASELINE_WARNING_CODES = {
    "gsd.governance_keywords_detected",
    "gsd.convention_unstructured",
    "gsd.malformed_task_block",
    "gsd.unmapped_section.execution_context",
    "gsd.unmapped_section.output",
    "gsd.unmapped_section.verification",
    "gsd.unmapped_section.success_criteria",
    "gsd.unmapped_section.interfaces",
    "speckit.status_inferred",
    "speckit.feature_boundary_heuristic",
    "speckit.task_unmatched",
    "gsd.inexpressible_field",
    "gsd.acceptance_criteria_truncated",
    "gsd.missing_extensions",
    "gsd.non_verifiable_criterion",
    "speckit.emit.no_spec_node",
    "speckit.emit.no_constraints",
    "gsd.emit.empty_constitution",
    "speckit.emit.empty_constitution",
}

def is_new_pattern(code: str) -> bool:
    if code in BASELINE_WARNING_CODES:
        return False
    # gsd.unmapped_section.{X} with any X is not a new pattern (D-06)
    if re.match(r"gsd\.unmapped_section\..+", code):
        return False
    return True
```

**Exit code interpretation** (from `src/ironspec/cli/translate.py` documented behavior, verified):
```
exit 0 = parse + validate clean, no warnings
exit 1 = crash OR error-severity parse warnings  -> fix required
exit 2 = parse succeeded with warnings            -> collect warning codes
```
For Gate 3: exit 1 = crash (fix required before gate can pass). Exit 0 or 2 = no crash.

**Critical pitfall** (from RESEARCH.md Pitfall 1): `--dry-run` still requires `--vault-path`. Always pass both:
```
["uv", "run", "ironspec", "translate", "--dry-run",
 str(spec_path), "--vault-path", "/tmp/gate3-scratch", "--project", "gate3"]
```

---

### `tests/test_schema_version_bump.py` (test, request-response)

**Analog:** `tests/test_models.py`

**Imports pattern** (lines 1-27 of `tests/test_models.py`):
```python
from __future__ import annotations

import pytest
from pydantic import ValidationError

from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    AnyIRNodeAdapter,
    PlanNode,
)
```

**Existing schema version test pattern to extend** (lines 291-307 of `tests/test_models.py`):
```python
def test_rejects_schema_version_major_mismatch(self):
    with pytest.raises(ValidationError, match="major version mismatch"):
        PlanNode(
            id="test-ver-001",
            title="Wrong Version",
            type="plan",
            schema_version="1.0.0",
        )

def test_accepts_schema_version_same_major_different_minor(self):
    node = PlanNode(
        id="test-ver-002",
        title="Compatible Version",
        type="plan",
        schema_version="0.9.0",
    )
    assert node.schema_version == "0.9.0"
```

**New tests needed for GATE-04** (after `CURRENT_SCHEMA_VERSION = "1.0.0"`):

The existing test at line 291 tests `schema_version="1.0.0"` being rejected when CURRENT is `"0.1.0"`. After the bump the polarity inverts: `0.x.x` must be rejected, `1.x.x` must be accepted. The new test file must cover both directions:

```python
class TestSchemaVersionBump:
    def test_rejects_zero_x_document_after_1_0_bump(self):
        """0.x.x documents rejected when CURRENT_SCHEMA_VERSION is 1.0.0."""
        with pytest.raises(ValidationError, match="major version mismatch"):
            PlanNode(
                id="test-ver-001",
                title="Old Version",
                type="plan",
                schema_version="0.1.0",
            )

    def test_accepts_one_x_document_after_1_0_bump(self):
        """1.x.x documents accepted when CURRENT_SCHEMA_VERSION is 1.0.0."""
        node = PlanNode(
            id="test-ver-002",
            title="New Version",
            type="plan",
            schema_version="1.0.0",
        )
        assert node.schema_version == "1.0.0"

    def test_current_schema_version_is_1_0_0(self):
        """CURRENT_SCHEMA_VERSION constant is exactly 1.0.0 after bump."""
        assert CURRENT_SCHEMA_VERSION == "1.0.0"
```

**Test class structure** -- all tests in `tests/test_models.py` use class-based grouping with descriptive class names (`TestCrossFieldValidators`, `TestSerialization`). Follow this pattern. No module-level test functions.

---

### `docs/loss-surface.md` (documentation)

**Analog:** `test-specs/reports/gate1-log.md`

Gate 1's loss surface section (lines 176-215 of `test-specs/reports/gate1-log.md`) is the direct structural predecessor. It establishes the vocabulary and format the new doc should follow.

**Structure from Gate 1 analog** (lines 176-215):
- Categorized by loss type (not by warning code)
- Table format: source artifact | typical lines | content | IR fate
- Separate "What Survives" / "What's Discarded" lists
- Quantified example with concrete percentages

**Theme categories from D-08:**
```
## Structural Loss
Warnings: gsd.unmapped_section.*, speckit.feature_boundary_heuristic
Examples: nested sections beyond plan/task boundary, ...

## Metadata Loss
Warnings: gsd.inexpressible_field, gsd.governance_keywords_detected, ...
Examples: fields present in source with no IR equivalent (execution_model, plans_count), ...

## Formatting Loss
Warnings: gsd.acceptance_criteria_truncated, speckit.task_unmatched, ...
Examples: source formatting that can't survive round-trip (XML attributes, markdown emphasis), ...
```

**File location:** `docs/loss-surface.md` (D-09). Versioned with the code. No vault copy.

---

### `src/ironspec/models/base.py` (model, constant change)

**Analog:** itself -- this is a targeted single-line change.

**Current constant** (line 12 of `src/ironspec/models/base.py`):
```python
CURRENT_SCHEMA_VERSION = "0.1.0"
```

**Target state after bump:**
```python
CURRENT_SCHEMA_VERSION = "1.0.0"
```

**Cascading effect** -- the `check_schema_version_compat` validator (lines 107-116) requires no change. After the constant changes to `"1.0.0"`, `current_major = 1`. Any document with `schema_version: "0.1.0"` has `doc_major = 0`, which != 1, and is rejected. This is D-11 by existing logic.

```python
@model_validator(mode="after")
def check_schema_version_compat(self) -> "IRNode":
    current_major = int(CURRENT_SCHEMA_VERSION.split(".")[0])
    doc_major = int(self.schema_version.split(".")[0])
    if current_major != doc_major:
        raise ValueError(
            f"Schema version incompatible: major version mismatch "
            f"(document {self.schema_version} vs current {CURRENT_SCHEMA_VERSION})"
        )
    return self
```

**Also change:** `version: str = "0.1.0"` on IRNode line 50 -- this is the default node version, separate from `CURRENT_SCHEMA_VERSION`. Should be bumped to `"1.0.0"` for consistency.

**pyproject.toml:** `version = "0.2.0"` on line 7. Bump to `"1.0.0"` per Open Question 3 resolution (D-13 discretion -- align package and schema versions).

---

### `CHANGELOG.md` (documentation)

**Analog:** none in codebase.

**Format reference:** Standard keepachangelog.com structure is the convention for Python projects. The planner should generate a minimal changelog covering the 1.0.0 stability guarantee per D-12. Key sections: Added, Changed, Breaking Changes (0.x.x rejection).

---

### `.planning/phases/07-gate-3-validation/batch1-results.md` and `batch2-results.md` (evidence artifacts)

**Analog:** `test-specs/reports/gate1-log.md`

**Structure to copy from gate1-log.md** (lines 1-15 and per-spec tracking pattern):
```markdown
# Gate 3 Batch [N] -- Results

## Summary
- Total specs: 10
- GSD specs: 5
- SpecKit specs: 5
- Crashes: [count]
- New warning patterns: [count or "none"]
- Batch result: [PASS / FAIL / IN PROGRESS]

## Per-Spec Tracking

### Spec 01: [project-name] ([GSD or SpecKit])
- Source: [project name + description]
- Spec path: [relative path passed to translate]
- Exit code: [0 / 1 / 2]
- Warning codes observed: [list or "none"]
- New patterns: [list or "none"]
- Notes: [crash description if exit 1]
```

---

## Shared Patterns

### Test Class Structure
**Source:** `tests/test_models.py` lines 111-466
**Apply to:** `tests/test_schema_version_bump.py`

All test files use:
- `from __future__ import annotations` at top
- Class-based grouping with PascalCase class names
- `pytest.raises(ValidationError, match=...)` for rejection tests
- Direct attribute assertions for acceptance tests
- No module-level test functions

### Model Import Pattern
**Source:** `tests/test_models.py` lines 8-27
**Apply to:** `tests/test_schema_version_bump.py`

```python
from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    AnyIRNodeAdapter,
    PlanNode,
    # ... add only what the test uses
)
```

### Subprocess Invocation Pattern
**Source:** `tests/test_translate_cli.py` lines 28-34 (CliRunner) -- translate to subprocess for batch script
**Apply to:** `scripts/gate3_batch.py`

Arg structure: `["translate", str(source_path), "--vault-path", str(vault_path), "--project", "gate3"]`
Dry-run arg: add `"--dry-run"` before `str(source_path)`.
Always pass `--vault-path` even in dry-run mode (Pitfall 1).

### Warning Code Baseline
**Source:** RESEARCH.md "Current Warning Code Baseline" section (verified via grep of src/)
**Apply to:** `scripts/gate3_batch.py` BASELINE_WARNING_CODES set

15 distinct code patterns (14 literal + 1 parameterized family `gsd.unmapped_section.*`). The full set is listed in the `scripts/gate3_batch.py` pattern assignment above.

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `CHANGELOG.md` | documentation | N/A | No changelog exists in the project. Use keepachangelog.com format. |

---

## Pre-existing Test Failures (must address in plan)

Two tests currently fail before Phase 7 starts (VERIFIED via `uv run python -m pytest tests/ -q`):

1. `tests/test_gsd_roundtrip.py::TestGate2::test_gate2_spec1_this_project` -- 3 unexplained diffs on ContextNode/ResearchNode content fields for PATTERN.md and RESEARCH.md files from phases 4/5
2. `tests/test_gsd_roundtrip.py::TestGsdRoundTripIntegration::test_real_project_passed` -- same root cause

These failures exist at `test_gsd_roundtrip.py`. After the schema bump, these tests will additionally fail due to `schema_version: 0.1.0` in serialized node content. The plan must resolve or explicitly defer these before 1.0.0 is cut.

---

## Fixture Update Scope

11 files in `tests/fixtures/` contain `schema_version: "0.1.0"` in frontmatter (confirmed via grep). All are under `tests/fixtures/vault/specs/ironspec/`. After the bump, any test that reads these files and validates the nodes through `AnyIRNodeAdapter.validate_python()` or `check_schema_version_compat` will fail. Plan must include a fixture update pass as part of the schema bump wave (D-13 discretion).

---

## Metadata

**Analog search scope:** `tests/`, `scripts/`, `src/ironspec/models/`, `docs/`, `test-specs/reports/`
**Files scanned:** 6 source files read directly + fixture grep
**Pattern extraction date:** 2026-04-19
