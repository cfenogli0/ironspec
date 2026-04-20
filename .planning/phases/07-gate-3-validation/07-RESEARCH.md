# Phase 7: Gate 3 Validation - Research

**Researched:** 2026-04-19
**Domain:** Pipeline stability validation, stranger spec sourcing, loss surface documentation, schema version bump
**Confidence:** HIGH

---

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** All stranger specs come from real open-source projects. No synthetic fixtures.
- **D-02:** Both tools equally -- ~5 GSD specs + ~5 SpecKit specs per batch.
- **D-03:** "Stranger" means never used in any IronSpec test/fixture AND from different project domains than those used during development. No spec-translation tools, no similar CLI projects.
- **D-04:** SpecKit specs sourced from other people's real open-source SpecKit projects.
- **D-05:** Two consecutive batches use 10 + 10 different specs (20 unique stranger specs total). No overlap between batches.
- **D-06:** "New warning category" = a fundamentally new warning pattern. Parameterized codes like `gsd.unmapped_section.{X}` firing with new values are fine (the pattern already exists). Only a novel warning pattern that doesn't match any existing code structure fails the gate.
- **D-07:** Parser crashes on first contact are expected and acceptable. Fix the parser, re-run the batch. Gate passes if the final run is clean with no new warning patterns. Fixes must not introduce new warning patterns.
- **D-08:** Loss surface doc: high-level categories grouping warnings by theme (structural loss, metadata loss, formatting loss) with examples. Not per-warning-code exhaustive breakdown.
- **D-09:** Loss surface doc lives in `docs/loss-surface.md`. Versioned with the code. No vault copy.
- **D-10:** Human review required before gate passes. Gate 3 does not pass until the loss surface doc is approved as acceptable.
- **D-11:** Schema 1.0.0 is a clean break. Validator rejects 0.x documents. Old documents must be re-imported from raw imports.
- **D-12:** Bump includes: CHANGELOG.md summarizing 1.0.0 stability guarantee, validator version check update (accept 1.x.x, reject 0.x.x), and field audit (review optional/required status before locking).
- **D-13:** Additional scope at Claude's discretion based on codebase state at bump time.

### Claude's Discretion

- How to discover and collect real open-source GSD/SpecKit projects for stranger specs
- Exact batch execution automation (script vs manual CLI invocations)
- Field audit specifics (which fields to review, promotion/deprecation decisions)
- CHANGELOG.md format and detail level
- Whether to update existing test fixtures from 0.x to 1.0.0 or leave them as-is

### Deferred Ideas (OUT OF SCOPE)

None -- discussion stayed within phase scope.
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| GATE-01 | 10 stranger specs parsed with zero crashes | Batch script using `ironspec translate --dry-run` per spec; crash = sys.exit(1) from translate command |
| GATE-02 | Two consecutive clean batches (20 total) with no new warning categories | Warning code pattern matching against the 15-code baseline; consecutive means Batch 1 clean before Batch 2 starts |
| GATE-03 | Known loss surface documented and reviewed | Aggregate parse_warnings and emit_warnings across all 20 runs; group by theme; write docs/loss-surface.md; human approval required |
| GATE-04 | Schema version bumped to 1.0.0 | Single constant change (CURRENT_SCHEMA_VERSION in base.py) cascades everywhere; validator rejects major=0 after bump |
</phase_requirements>

---

## Summary

Phase 7 is an operational gate, not a feature build. The codebase is complete from Phases 1-6; this phase runs it against unknown real-world inputs and documents what we learn. The four gate requirements are sequential: collect stranger specs, run two consecutive clean batches, document the loss surface, then bump the schema to 1.0.0.

The primary execution path is `ironspec translate --dry-run <source> --vault-path /tmp/gate3-vault --project gate3`, which runs the full parse+validate pipeline without vault writes and exits 0 (clean), 1 (crash or error-severity warning), or 2 (warnings). This is the correct crash detection mechanism. A script aggregates these exit codes and collects warning codes from stdout/stderr for new-pattern detection.

The schema bump is straightforward mechanically: one constant (`CURRENT_SCHEMA_VERSION = "0.1.0"` in `src/ironspec/models/base.py`) plus version string in `pyproject.toml`, the validator's major-version guard already rejects mismatches, docs need updating, and a CHANGELOG.md needs to be created. The field audit must happen before locking, examining which IRNode fields have actually been exercised across the 20 stranger specs.

**Primary recommendation:** Plan four sequential waves: (1) stranger spec collection, (2) Batch 1 execution + any crash fixes, (3) Batch 2 execution + loss surface doc + human review, (4) schema bump + CHANGELOG + field audit.

---

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Stranger spec sourcing | Human/research | -- | Requires judgment about project domain; cannot be automated |
| Batch execution | CLI / Python script | ironspec translate | Script invokes translate per spec and captures exit codes + warning codes |
| New-pattern detection | Script logic | Warning model | Compare warning `code` fields against the 15-code baseline |
| Loss surface documentation | Markdown doc | Warning aggregation script | Human-authored summary with data from batch runs |
| Schema version bump | src/ironspec/models/base.py | pyproject.toml, docs/ | CURRENT_SCHEMA_VERSION constant cascades to all parsers/models |
| Validator version guard | src/ironspec/models/base.py | check_schema_version_compat | Already rejects major version mismatch; change from 0->1 makes it reject 0.x.x |
| Field audit | src/ironspec/models/ + docs/ir-schema.md | batch run data | Review optional/required promotions using real stranger spec coverage |

---

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| ironspec (this project) | 0.2.0 [VERIFIED: pyproject.toml] | translate/validate pipeline | The system under test |
| Python | >=3.11 [VERIFIED: pyproject.toml] | Batch script language | Matches project constraint |
| uv | installed [VERIFIED: uv.lock present] | Run commands in venv | `uv run ironspec` pattern established in project |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pydantic | >=2.10 [VERIFIED: pyproject.toml] | Model validation | Already in place; version check is model validator |
| subprocess / os | stdlib | Batch script invocation | If automating translate invocations in a Python script |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `ironspec translate --dry-run` | Direct Python import of parsers | translate is the integration path matching real user behavior; parser import bypasses CLI error handling |
| Python batch script | Shell script | Python handles edge cases more cleanly (path quoting, error accumulation) |

**Installation:** No new packages required. [VERIFIED: all needed packages in pyproject.toml]

---

## Architecture Patterns

### System Architecture Diagram

```
Stranger spec dirs (GSD) ──┐
                           ├──> batch_script.py ──> ironspec translate --dry-run
Stranger spec dirs (SK) ───┘         │
                                     ├── exit 0: clean run
                                     ├── exit 1: crash or error-severity -> fix parser -> re-run
                                     └── exit 2: warnings -> collect warning codes

                          Warning codes (per run)
                                     │
                                     v
                          new_pattern_detector.py
                                     │
                          compare against BASELINE_CODES (15 codes)
                                     │
                             ┌───────┴────────┐
                          new code?         existing pattern?
                             │                    │
                          FAIL gate           accumulate for loss surface doc
                                                  │
                                                  v
                                         docs/loss-surface.md (human authors)
                                                  │
                                          human review -> approve
                                                  │
                                                  v
                                      CURRENT_SCHEMA_VERSION = "1.0.0"
                                      pyproject.toml version bump
                                      CHANGELOG.md created
```

### Recommended Project Structure

```
.planning/phases/07-gate-3-validation/
├── batch1-results.md        # per-spec exit codes, warning codes, crash notes
├── batch2-results.md        # same for second batch
└── gate3-log.md             # overall gate pass/fail record

scripts/
└── gate3_batch.py           # batch execution script (at Claude's discretion)

docs/
└── loss-surface.md          # new file (D-09), lives in repo

CHANGELOG.md                 # new file (D-12)
src/ironspec/models/base.py  # CURRENT_SCHEMA_VERSION = "1.0.0"
pyproject.toml               # version = "1.0.0"
```

### Pattern 1: Batch Execution Script

**What:** Run `ironspec translate --dry-run` on each stranger spec, capture exit code and stdout, accumulate warning codes.
**When to use:** Both batches.

```python
# [ASSUMED] Illustrative pattern -- not verified against existing scripts
import subprocess
from pathlib import Path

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

### Pattern 2: New-Pattern Detection

**What:** Compare warning codes from a batch run against the baseline. A "new pattern" is a code that doesn't match any existing code structure.
**When to use:** After each batch run.
**Decision D-06:** `gsd.unmapped_section.NEW_SECTION` is NOT a new pattern (parameterized). A brand-new prefix or structural form IS a new pattern.

```python
# [ASSUMED] Pattern matching logic
import re

def is_new_pattern(code: str, baseline: set[str]) -> bool:
    if code in baseline:
        return False
    # Parameterized pattern: gsd.unmapped_section.{X} -- not new
    if re.match(r"gsd\.unmapped_section\..+", code):
        return False
    # Any other code not in baseline is a new pattern
    return True
```

### Pattern 3: Schema Version Bump

**What:** Change `CURRENT_SCHEMA_VERSION` from `"0.1.0"` to `"1.0.0"` in `src/ironspec/models/base.py`. The existing `check_schema_version_compat` validator already rejects major version mismatches -- this change makes it reject all 0.x.x documents.
**When to use:** Wave 4, after gate criteria are met.

The existing validator logic [VERIFIED: src/ironspec/models/base.py lines 108-116]:
```python
current_major = int(CURRENT_SCHEMA_VERSION.split(".")[0])
doc_major = int(self.schema_version.split(".")[0])
if current_major != doc_major:
    raise ValueError(...)
```

When `CURRENT_SCHEMA_VERSION = "1.0.0"`, `current_major = 1`. Any 0.x.x document has `doc_major = 0`, which != 1, so it is rejected. This is D-11 behavior from existing code without additional logic.

### Pattern 4: Loss Surface Documentation Structure

**What:** Categorize warnings by type of loss, not by code.
**Theme categories (D-08):**
- Structural loss: tree structure that doesn't map to IR fields (e.g., nested sections beyond plan/task boundary)
- Metadata loss: fields present in source that have no IR equivalent (e.g., `execution_model`, `plans_count` in GSD extensions)
- Formatting loss: source formatting that can't survive round-trip (e.g., XML attributes, markdown emphasis)

### Anti-Patterns to Avoid

- **Running translate with vault writes during batch:** Use `--dry-run` only. Gate 3 is a validation pass, not a translation session.
- **Treating `gsd.unmapped_section.{X}` with new X as a new pattern:** D-06 is explicit -- parameterized codes with new values are not new warning categories.
- **Bumping schema before both batches are clean:** D-11/D-12 require gate criteria first, then bump. Reversing order invalidates test fixture compatibility.
- **Leaving test fixtures at 0.x after bump:** Once CURRENT_SCHEMA_VERSION is 1.0.0, parser-generated nodes will have schema_version=1.0.0 and the validator will reject old 0.x.x fixture files if they are re-validated. Existing fixture .md files stored in tests/ that have `schema_version: 0.1.0` in frontmatter will fail `ironspec validate` after the bump. D-13 says this is at Claude's discretion -- plan should address it.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Warning code parsing from stdout | Custom output scraping | Structured output: `ironspec translate` already prints warnings via click; capture stderr+stdout and parse them | The translate command surfaces warning codes in its output |
| Version compatibility logic | New semver library | Existing `check_schema_version_compat` in base.py already handles major-version matching | Adding a semver library is unnecessary overhead |
| Spec sourcing automation | GitHub API scraper | Manual collection per D-01 + D-03 judgment; humans are better at "different domain" assessment | D-03 requires domain judgment that can't be automated reliably |

**Key insight:** The pipeline is already built. Gate 3 is a test harness + documentation + housekeeping phase.

---

## Current Warning Code Baseline

All existing warning codes as of Phase 6 [VERIFIED: grep of src/]:

**Parse warnings:**
| Code | Location | Parameterized? |
|------|----------|----------------|
| `gsd.governance_keywords_detected` | parsers/gsd.py | No |
| `gsd.convention_unstructured` | parsers/_conventions.py | No |
| `gsd.malformed_task_block` | parsers/_plan.py | No |
| `gsd.unmapped_section.{X}` | parsers/_plan.py | Yes -- X is section name |
| `speckit.status_inferred` | parsers/speckit.py | No |
| `speckit.feature_boundary_heuristic` | parsers/speckit.py | No |
| `speckit.task_unmatched` | parsers/_tasks.py | No |

**Emit warnings:**
| Code | Location | Parameterized? |
|------|----------|----------------|
| `gsd.inexpressible_field` | emitters/gsd.py | No |
| `gsd.acceptance_criteria_truncated` | emitters/gsd.py | No |
| `gsd.missing_extensions` | emitters/_plan.py | No |
| `gsd.non_verifiable_criterion` | emitters/_plan.py | No |
| `gsd.emit.empty_constitution` | emitters/_conventions_emit.py | No |
| `speckit.emit.no_spec_node` | emitters/speckit.py | No |
| `speckit.emit.no_constraints` | emitters/_technical_plan.py | No |
| `speckit.emit.empty_constitution` | emitters/_constitution.py | No |

Total: 15 distinct code patterns (14 literal + 1 parameterized family).

---

## Common Pitfalls

### Pitfall 1: `--dry-run` still requires `--vault-path`

**What goes wrong:** `ironspec translate --dry-run <source>` fails with missing option error because `--vault-path` is `required=True` on the click command.
**Why it happens:** The translate command signature requires vault-path even for dry runs (it's used in dry-run preview output via `_route_node`). [VERIFIED: src/ironspec/cli/translate.py line 222]
**How to avoid:** Always pass `--vault-path /tmp/gate3-scratch --project gate3` even for dry-run invocations.
**Warning signs:** `Error: Missing option '--vault-path'` before any spec is processed.

### Pitfall 2: Test fixture schema_version mismatch after bump

**What goes wrong:** After CURRENT_SCHEMA_VERSION changes to 1.0.0, any test that calls `AnyIRNodeAdapter.validate_python(node.model_dump())` with a node that has `schema_version: "0.1.0"` in its frontmatter will raise a ValidationError.
**Why it happens:** The `check_schema_version_compat` validator on IRNode compares majors; current_major=1 != doc_major=0 -> ValueError.
**How to avoid:** As part of the schema bump plan, audit all test fixture .md files in `tests/fixtures/` and `test-specs/` and update their `schema_version` fields, OR update the fixtures to be generated fresh from the new parsers.
**Warning signs:** Sudden cascade of test failures on `test_models.py`, `test_gsd_parser.py`, etc. after the bump.

### Pitfall 3: GSD stranger specs without a ROADMAP.md

**What goes wrong:** `detect_gsd` returns confidence=none if the stranger GSD project doesn't have the standard `.planning/ROADMAP.md` + `.planning/phases/` + PLAN.md structure. translate with `--from auto` exits 1.
**Why it happens:** The three-indicator heuristic in `detect_gsd` requires all three markers. Some GSD projects may have different structures. [VERIFIED: parsers/gsd.py lines 30-55]
**How to avoid:** For each stranger spec, manually verify it has the expected structure before including in the batch OR pass `--from gsd` explicitly.
**Warning signs:** `ERROR: Could not auto-detect source tool` on translate runs.

### Pitfall 4: Round-trip test failures on this project after schema bump

**What goes wrong:** `test_gate2_spec1_this_project` (currently failing with 3 unexplained diffs on context/research nodes) will become a schema version mismatch failure after the 1.0.0 bump if the project's `.planning/` PATTERN and RESEARCH files are parsed -- they have content that the context/research parsers don't round-trip perfectly.
**Why it happens:** The test already shows 3 unexplained diffs on context/research nodes from Phase 5 PATTERN.md and RESEARCH.md files. After the bump the same structural issue remains.
**How to avoid:** The schema bump plan should address the existing 2 test failures (`test_gate2_spec1_this_project` and `test_real_project_passed`) as part of D-13 discretionary cleanup.
**Warning signs:** These tests currently fail [VERIFIED: uv run python -m pytest tests/ -q]. Note them explicitly in the plan.

### Pitfall 5: Consecutive batch requirement ordering

**What goes wrong:** Running both batches simultaneously or in quick succession without verifying Batch 1 is clean first.
**Why it happens:** D-05 says "two consecutive clean batches" -- consecutive means Batch 2 only starts after Batch 1's final run is confirmed clean (no new warning patterns, no crashes).
**How to avoid:** Plan as two separate waves with an explicit "Batch 1 clean verified" checkpoint between them.

---

## Code Examples

### Checking translate exit code

[VERIFIED: src/ironspec/cli/translate.py]
```
Exit 0  = parse + validate clean, no warnings
Exit 1  = crash OR error-severity parse warnings
Exit 2  = parse succeeded with warnings (info or warn severity)
```
For Gate 3 purposes: exit 1 = crash (fix required), exit 0 or 2 = no crash.

### Schema version check logic (existing, unmodified)

[VERIFIED: src/ironspec/models/base.py lines 107-116]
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

After bump: `CURRENT_SCHEMA_VERSION = "1.0.0"` -> `current_major = 1`. Any 0.x.x document rejected.

### Confirmed unmapped sections list

[VERIFIED: src/ironspec/parsers/_plan.py lines 95-101]
```python
_UNMAPPED_SECTIONS = [
    "execution_context",
    "output",
    "verification",
    "success_criteria",
    "interfaces",
]
```
These fire `gsd.unmapped_section.{section}` warnings -- all existing patterns, not new.

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Manual IR translation (Gate 1) | Automated pipeline via `ironspec translate` | Phase 3-6 | Gate 3 can test against real projects automatically |
| 0.x.x schema (unstable) | 1.0.0 (stability guarantee) | This phase | Downstream tooling can rely on major version compat |

**Deprecated/outdated:**
- Manual spec translations in `test-specs/gsd/*.md` and `test-specs/speckit/*.md`: These are Gate 1 artifacts. They remain valid as reference fixtures but are not re-run for Gate 3.
- Schema `0.1.0` as the current version: Will be retired after this phase. All documents written against 0.x.x must be re-imported from raw nodes if needed under 1.0.0 (D-11).

---

## Existing Pre-conditions and Blockers

### Pre-existing test failures (must be addressed in plan)

[VERIFIED: uv run python -m pytest tests/ -q]

Two tests currently fail before this phase starts:
1. `test_gsd_roundtrip.py::TestGate2::test_gate2_spec1_this_project` -- 3 unexplained diffs on ContextNode/ResearchNode content fields for PATTERN.md and RESEARCH.md files from phases 4/5
2. `test_gsd_roundtrip.py::TestGsdRoundTripIntegration::test_real_project_passed` -- same root cause

These are not introduced by Phase 7. They must be resolved as part of the schema bump cleanup wave (D-13) or acknowledged as known limitations before 1.0.0 is cut.

### CURRENT_SCHEMA_VERSION change scope

[VERIFIED: grep of src/] CURRENT_SCHEMA_VERSION is imported and used in 12+ parser files. All use the constant from `ironspec.models.base` -- changing the constant propagates everywhere without per-file edits.

---

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | The batch script pattern shown (subprocess + dry-run) is recommended; no existing gate3 script exists in scripts/ | Architecture Patterns | If a script already exists, the plan should extend it rather than create new |
| A2 | `/tmp/gate3-scratch` is a suitable scratch vault path for dry-run invocations | Pitfalls | If /tmp is restricted, a different temp path is needed; low risk on macOS |
| A3 | Existing test fixture .md files in tests/fixtures/ contain `schema_version: 0.1.0` in frontmatter and will need updating after bump | Pitfalls | Could be auto-generated by parsers (and thus not stored as static files), reducing the scope of needed updates |

---

## Open Questions (RESOLVED)

1. **Stranger spec discovery** (RESOLVED)
   - What we know: D-03 excludes spec-translation tools and similar CLI projects; D-04 requires real open-source SpecKit projects from other people.
   - What's unclear: How many real open-source SpecKit projects are publicly available? SpecKit is a niche tool.
   - Recommendation: Plan should include a "discover + collect" task with a fallback -- if fewer than 5 real SpecKit projects are findable, the plan task should allow selecting from GSD projects that have `.specify/` directories or asking user to provide URLs.
   - Resolution: Plan 01 Task 2 includes fallback escalation to user if fewer than 5 SpecKit projects are findable.

2. **Pre-existing round-trip test failures** (RESOLVED)
   - What we know: 2 tests fail currently on ContextNode/ResearchNode content diffs. [VERIFIED]
   - What's unclear: Root cause -- is it truncation, whitespace, or a real semantic diff? Not investigated in this research pass.
   - Recommendation: Plan a task in the schema bump wave to diagnose and fix (or document as known limitation) before 1.0.0 is cut. Shipping 1.0.0 with failing Gate 2 tests is a problem.
   - Resolution: Plan 03 Task 2 diagnoses and fixes or xfails these tests before 1.0.0 is cut.

3. **pyproject.toml version alignment** (RESOLVED)
   - What we know: pyproject.toml has `version = "0.2.0"`. Schema version and package version are separate.
   - What's unclear: Should the package version also become 1.0.0 when schema becomes 1.0.0? Or can they diverge?
   - Recommendation: [ASSUMED] Align them -- bump pyproject.toml to `1.0.0` when CURRENT_SCHEMA_VERSION becomes `1.0.0`. Documents the public API stability guarantee consistently. This is at Claude's discretion (D-13).
   - Resolution: Plan 03 Task 1 bumps pyproject.toml to 1.0.0 under D-13 discretion, aligning package and schema versions.

---

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.11+ | batch script, ironspec | checked via uv | 3.14.x (via uv venv) [VERIFIED: uv run works] | -- |
| uv | run ironspec in venv | installed [VERIFIED: uv.lock present] | -- | pip install -e . then ironspec directly |
| ironspec CLI | batch execution | installed [VERIFIED: uv run ironspec --help] | 0.2.0 | -- |
| Real GSD projects (stranger specs) | GATE-01, GATE-02 | [ASSUMED] findable on GitHub | -- | N/A -- no fallback per D-01 |
| Real SpecKit projects (stranger specs) | GATE-01, GATE-02 | Unknown -- SpecKit is niche | -- | If <5 findable, escalate to user per Open Question 1 |

**Missing dependencies with no fallback:**
- Real open-source SpecKit projects from different domains: discovery work required before batch execution can begin.

---

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest 8.x |
| Config file | pyproject.toml `[tool.pytest.ini_options]` |
| Quick run command | `uv run python -m pytest tests/ -q` |
| Full suite command | `uv run python -m pytest tests/ -v` |

### Phase Requirements -> Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| GATE-01 | 10 stranger specs parsed with zero crashes | manual/smoke | batch script exit codes | No -- Wave 0 |
| GATE-02 | Two consecutive clean batches, no new warning categories | manual/smoke | batch script + pattern detector | No -- Wave 0 |
| GATE-03 | Loss surface documented and reviewed | manual-only | N/A -- human approval required | No |
| GATE-04 | Schema 1.0.0 -- validator rejects 0.x.x | unit | `uv run python -m pytest tests/test_models.py -k schema_version -x` | Yes (partial -- compat test exists, 1.0.0 rejection test needed) |

### Sampling Rate

- Per task commit: `uv run python -m pytest tests/ -q`
- Per wave merge: `uv run python -m pytest tests/ -v`
- Phase gate: Full suite green before `/gsd-verify-work`. Note: 2 existing failures must be resolved or explicitly deferred.

### Wave 0 Gaps

- [ ] `tests/test_schema_version_bump.py` -- covers GATE-04: test that 0.x.x documents are rejected after 1.0.0 bump, and that 1.x.x documents are accepted
- [ ] `scripts/gate3_batch.py` -- covers GATE-01/GATE-02: batch execution harness (or equivalent manual invocation script)
- [ ] `batch1-results.md` and `batch2-results.md` in `.planning/phases/07-gate-3-validation/` -- evidence artifacts for gate pass

---

## Security Domain

No new authentication, input validation, cryptography, or access control surfaces are introduced by this phase. The `assert_vault_access` boundary enforcement remains in place. Phase 7 is read-only against the pipeline: it runs translate in `--dry-run` mode, writes only documentation and schema constants.

---

## Sources

### Primary (HIGH confidence)

- `src/ironspec/models/base.py` -- CURRENT_SCHEMA_VERSION constant, check_schema_version_compat validator, version mismatch logic [VERIFIED]
- `src/ironspec/cli/translate.py` -- translate command, --dry-run flag, --vault-path required, exit code behavior [VERIFIED]
- `src/ironspec/parsers/gsd.py`, `parsers/speckit.py`, `parsers/_plan.py`, `parsers/_conventions.py`, `parsers/_tasks.py` -- all warning codes [VERIFIED via grep]
- `src/ironspec/emitters/gsd.py`, `emitters/speckit.py`, `emitters/_plan.py`, `emitters/_conventions_emit.py`, `emitters/_constitution.py`, `emitters/_technical_plan.py` -- all emit warning codes [VERIFIED via grep]
- `pyproject.toml` -- package version 0.2.0, Python constraint, dependencies [VERIFIED]
- `uv run python -m pytest tests/ -q` output -- 2 pre-existing test failures confirmed [VERIFIED]
- `.planning/phases/07-gate-3-validation/07-CONTEXT.md` -- all user decisions [VERIFIED]

### Secondary (MEDIUM confidence)

- `test-specs/reports/gate1-log.md` -- Gate 1 methodology reference for batch protocol [VERIFIED: file exists and was read]
- `src/ironspec/parsers/_plan.py lines 95-101` -- _UNMAPPED_SECTIONS list [VERIFIED]

### Tertiary (LOW confidence)

- Open Question 1 (SpecKit project availability) -- based on knowledge of SpecKit's niche status; not verified by external search

---

## Metadata

**Confidence breakdown:**

- Baseline warning codes: HIGH -- grepped directly from source
- Schema bump mechanics: HIGH -- read base.py validator logic directly
- Batch execution pattern: MEDIUM -- translate CLI verified, script pattern is illustrative/ASSUMED
- Stranger spec sourcing: LOW -- dependent on external project discovery; SpecKit availability unknown
- Pre-existing test failures: HIGH -- verified by running test suite

**Research date:** 2026-04-19
**Valid until:** N/A -- this is implementation research against a fixed codebase, not ecosystem research
