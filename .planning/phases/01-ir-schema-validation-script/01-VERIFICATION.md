---
phase: 01-ir-schema-validation-script
verified: 2026-03-27T21:00:00Z
status: passed
score: 4/5 must-haves verified (1 needs human judgment)
human_verification:
  - test: "Review constitution-as-node observations in test-specs/reports/constitution-observations.md and gate1-log.md. Determine whether the documented observations constitute a sufficient 'verdict' for ROADMAP Success Criterion #3, or whether a formal keep/kill ruling is required before Phase 2 can proceed."
    expected: "Either (a) the observations are accepted as the Phase 1 deliverable (verdict deferred to Phase 2 per D-09), or (b) a formal keep/kill statement is added to gate1-log.md before closing Phase 1."
    why_human: "ROADMAP SC #3 says 'documented verdict' but D-09 in CONTEXT.md explicitly defers the verdict to Phase 2. The implementation followed D-09. Whether SC #3 is satisfied by observations alone vs requiring an explicit ruling is a product-level judgment call, not a code-level check."
  - test: "Review gate1-log.md Known Loss Surface section and confirm whether the 93% content loss finding (GSD granularity model) blocks the Phase 1 gate or is acceptable as a documented known issue for Phase 2 research."
    expected: "The gate1-log already documents this as a 'qualified PASS' with the granularity model flagged for Phase 2. Confirm this disposition is acceptable to proceed."
    why_human: "The loss surface finding is architecturally significant (the one-node-per-phase model may be incompatible with the project's near-lossless round-trip goal). Whether this is a Gate 1 blocker or a Phase 2 research item requires human judgment."
---

# Phase 1: IR Schema & Validation Script Verification Report

**Phase Goal:** Schema is stable enough that manual translation of 10 real specs introduces no new field categories in the final 3
**Verified:** 2026-03-27T21:00:00Z
**Status:** human_needed
**Re-verification:** No — initial verification

---

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | IR schema defines every field with type and required/optional/recommended status, justified by real spec data | VERIFIED | docs/ir-schema.md contains all 27 fields with type, required status in Field Status Reference table; type enum and governed_by edge added per SCHM-05 |
| 2 | Validation script reports field coverage (mapped, warned, unmapped, extensions) when run against a spec | VERIFIED | scripts/validate_coverage.py (645 lines), 16 tests passing, batch run on 12 specs confirms terminal table output with all four classification statuses |
| 3 | Constitution-as-node fidelity has been compared against constraint flattening with a documented verdict | PARTIAL | Observations documented in test-specs/reports/constitution-observations.md for 4 SpecKit specs; D-09 explicitly defers verdict to Phase 2 — ROADMAP SC #3 uses "verdict" but implementation follows D-09 "data gathering only" |
| 4 | 10 real specs have been manually translated to IR with zero new field categories in the final 3 (Gate 1) | VERIFIED | 12 spec files exist; gate1-log.md tracks all 10 counted specs; specs 8/9/10 explicitly show `new_fields_discovered: []`; Gate 1 PASS (qualified) |
| 5 | Extension fields crossing the >30% appearance threshold are flagged by the validation script | VERIFIED | Batch run flags 8 extension fields (42% and 33% threshold); gate1-log.md documents explicit REJECT rationale for all 8 |

**Score:** 4/5 truths fully verified; 1 (SC #3) is PARTIAL pending human verdict

---

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `docs/ir-schema.md` | Updated schema with type field and governed_by edge | VERIFIED | Contains `type: enum`, `governed_by:`, `governed-by` edge type in Edge Types table, both rows in Field Status Reference table |
| `tests/test_schema_fields.py` | Schema field validation tests | VERIFIED | 27-field SCHEMA_FIELDS dict; exports test_required_fields, test_constitution_type, test_governed_by_edge, test_status_enum_values, test_source_tool_enum_values, test_schema_field_count; all 8 tests pass |
| `tests/conftest.py` | Shared test fixtures | VERIFIED | Contains sample_spec_frontmatter, sample_constitution_frontmatter, sample_parsed_spec_frontmatter fixtures |
| `pyproject.toml` | pytest configuration | VERIFIED | Contains `[tool.pytest.ini_options]` and `testpaths = ["tests"]` |
| `test-specs/gsd/01-acme-platform-inventory.md` | First manually translated GSD spec | VERIFIED | Has YAML frontmatter, all required fields, schema_version=0.1.0, type=spec, source_tool=gsd |
| `scripts/validate_coverage.py` | Standalone validation script | VERIFIED | 645 lines, shebang line present, contains SCHEMA_FIELDS dict, parse_ir_document, classify_fields, coverage_summary, detect_promotion_candidates, record_constitution_observations, batch_analyze, single_analyze, format_terminal_table, format_markdown_report, main with argparse |
| `tests/test_validate_coverage.py` | Validation script tests | VERIFIED | 16 tests present, all importing from scripts.validate_coverage, all 16 passing |
| `test-specs/gsd/04-acme-platform-security.md` | GSD spec 4 | VERIFIED | Required frontmatter, governed_by absent (correct — GSD), translation notes present |
| `test-specs/gsd/05-acme-platform-tests.md` | GSD spec 5 | VERIFIED | Required frontmatter, translation notes present |
| `test-specs/speckit/02-speckit-feature-auth.md` | SpecKit auth spec with governed_by | VERIFIED | governed_by present in frontmatter, translation notes present |
| `test-specs/speckit/03-speckit-feature-deploy.md` | SpecKit deploy spec with governed_by | VERIFIED | governed_by present in frontmatter, translation notes present |
| `test-specs/speckit/04-speckit-feature-api.md` | SpecKit API spec with governed_by | VERIFIED | governed_by present in frontmatter, translation notes present |
| `test-specs/synthetic/missing-sections.md` | Sparse edge case spec | VERIFIED | Only required fields in YAML frontmatter (context/in_scope/constraints only in body prose, not frontmatter) |
| `test-specs/synthetic/extension-heavy.md` | Extension-heavy spec | VERIFIED | 9 extension fields in extensions.data: priority_score, team_size, sprint_velocity, risk_rating, custom_tags, estimated_effort_hours, business_unit, compliance_level, review_committee |
| `test-specs/reports/gate1-log.md` | Gate 1 field stability log | VERIFIED | Tracks all 10 specs, per-spec new_fields_discovered lists, specs 8/9/10 explicitly empty, Gate 1 PASS verdict with qualification, extension rejection rationale for all 8 >30% candidates, Known Loss Surface section documenting GSD granularity model |
| `test-specs/reports/coverage-summary.md` | Batch coverage report | VERIFIED | Generated by --batch --report; 12 specs covered; contains "# Coverage Report"; includes "Extension Threshold Candidates (>30%)" section and "Constitution Observations" section |
| `test-specs/reports/constitution-observations.md` | Constitution observation data | VERIFIED | Contains "## Constitution Observations", entries for speckit-template-feature-001 (Spec 06), speckit-webapp-auth-001 (Spec 08), speckit-webapp-deploy-001 (Spec 09), speckit-webapp-api-001 (Spec 10), "## Aggregate Observations" section, raw Python data structures for Phase 2 |

---

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `tests/test_schema_fields.py` | `docs/ir-schema.md` | SCHEMA_FIELDS dict mirrors schema doc | VERIFIED | SCHEMA_FIELDS dict at module scope with 27 fields matching ir-schema.md field definitions |
| `tests/conftest.py` | `test-specs/` | Fixtures load real translated spec structure | VERIFIED | Fixtures define dict shapes matching IR format used in test-specs |
| `scripts/validate_coverage.py` | `tests/test_schema_fields.py` | Copies SCHEMA_FIELDS dict (standalone per D-04) | VERIFIED | SCHEMA_FIELDS in validate_coverage.py is an identical copy of the dict in test_schema_fields.py |
| `scripts/validate_coverage.py` | `test-specs/` | Reads IR documents with YAML frontmatter | VERIFIED | parse_ir_document function used in batch_analyze; batch run processes all 12 test-specs |
| `tests/test_validate_coverage.py` | `scripts/validate_coverage.py` | Imports all validation functions | VERIFIED | Imports parse_ir_document, classify_fields, coverage_summary, detect_promotion_candidates, format_markdown_report, format_terminal_table, record_constitution_observations, batch_analyze, single_analyze |
| `test-specs/reports/gate1-log.md` | `test-specs/` | References all 10 tracked specs | VERIFIED | Per-spec sections for Specs 01-10 each reference file path under test-specs/ |
| `test-specs/reports/coverage-summary.md` | `scripts/validate_coverage.py` | Generated by --batch --report | VERIFIED | Report header "Generated for 12 spec(s)" confirms script-generated output |
| `test-specs/reports/constitution-observations.md` | `test-specs/speckit/` | Constitution observations from SpecKit specs | VERIFIED | Entries for speckit-template-feature-001, speckit-webapp-auth-001, speckit-webapp-deploy-001, speckit-webapp-api-001; all contain has_constitution data |

---

### Data-Flow Trace (Level 4)

Not applicable. This phase produces no components rendering dynamic data from a live data source — it produces Python scripts, test fixtures, and static translated spec files. The "data flow" is validate_coverage.py reading spec files from disk; this was verified directly by running the batch command.

---

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| All 24 tests pass | `pytest tests/ -x` | 24 passed in 0.05s | PASS |
| Batch validation runs on 12 specs | `python3 scripts/validate_coverage.py --batch test-specs/` | Exits 0; prints per-spec tables + Extension Promotion Candidates (>30%) + Constitution Observations + Batch Summary (12 specs, 51% mapped) | PASS |
| All 12 spec files have valid frontmatter with required fields | Python YAML parse check | OK: 12 specs validated, all required fields present, schema_version=0.1.0, type in (spec, constitution) | PASS |
| Specs 8/9/10 have governed_by and translation notes | Spot-check 3 files | All three: governed_by=True, translation_notes=True | PASS |
| extension-heavy has 5+ extension fields | Python frontmatter check | 9 extension fields in extensions.data | PASS |
| gate1-log.md records Gate 1 PASS | File read | "Gate 1: PASS (qualified)" with 4 verdict checkboxes all checked | PASS |

---

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|------------|-------------|--------|----------|
| SCHM-01 | 01-01 | IR schema defines typed fields with required/optional/recommended status | SATISFIED | docs/ir-schema.md Field Status Reference table; SCHEMA_FIELDS dict with 27 fields; 8 contract tests passing |
| SCHM-05 | 01-01 | Constitution modeled as separate node type (type: spec \| constitution) with governed_by relationship edge | SATISFIED | docs/ir-schema.md contains `type: enum` with spec\|constitution values; governed_by in RELATIONSHIPS section; governed-by in Edge Types table |
| SCHM-06 | 01-02 | Extension fields require written justification; fields in >30% of specs flagged for promotion decision | SATISFIED | validate_coverage.py detect_promotion_candidates function; batch run flags 8 fields; gate1-log.md Extension Frequency Analysis with REJECT rationale for all 8 |
| VALD-02 | 01-02 | Validation script reports field coverage (mapped, warned, unmapped, extensions) against real specs | SATISFIED | classify_fields and coverage_summary functions; terminal table output confirmed; coverage-summary.md generated with all 4 statuses |
| VALD-03 | 01-02 | Validation script detects extension fields crossing >30% appearance threshold | SATISFIED | detect_promotion_candidates with configurable threshold; batch output shows 8 candidates with percentages |
| VALD-04 | 01-02 | Validation script compares constitution-as-node fidelity vs constraint flattening | PARTIAL | record_constitution_observations implemented and running; observations documented for 4 SpecKit specs; D-09 defers verdict to Phase 2; ROADMAP SC #3 says "documented verdict" — see Human Verification #1 |
| VALD-05 | 01-03 | Gate 1 manual translation completed on 10 real specs with zero new field categories in final 3 | SATISFIED | 12 spec files, 10 counted toward Gate 1; specs 8/9/10 all have `new_fields_discovered: []`; gate1-log.md "Gate 1: PASS (qualified)" |

**Orphaned Requirements Check:** REQUIREMENTS.md Traceability table maps SCHM-01, SCHM-05, SCHM-06, VALD-02, VALD-03, VALD-04, VALD-05 to Phase 1 — all accounted for above. No orphaned requirements.

---

### Anti-Patterns Found

| File | Pattern | Severity | Impact |
|------|---------|----------|--------|
| `test-specs/synthetic/missing-sections.md` | Body prose mentions `context:`, `in_scope:`, `constraints:` — raw grep finds matches, but they are in body text (intentionally documenting omitted fields), NOT in frontmatter | Info | Not a stub — the frontmatter correctly omits these fields; the body correctly documents why |
| `test-specs/reports/coverage-summary.md` | Extension Threshold section shows "PROMOTE or REJECT with rationale" as the recommendation for all candidates — the written rationale lives in gate1-log.md, not in coverage-summary.md | Warning | Minor: the report points to candidates but doesn't inline the rejection rationale. This is by design (the report is script-generated; rationale is in gate1-log). Acceptable for Phase 1. |

No blockers found. All scripts are fully implemented (not stubs). No TODOs, FIXMEs, or placeholder returns in the core artifacts.

---

### Human Verification Required

#### 1. Constitution-as-node verdict vs observations

**Test:** Read test-specs/reports/constitution-observations.md and gate1-log.md. Determine whether the Phase 1 deliverable satisfies ROADMAP Success Criterion #3: "Constitution-as-node fidelity has been compared against constraint flattening with a documented verdict."

**Expected:** Either the observations document (which shows what information is preserved vs lost in flattening, with wiring complexity = Simple for all 4 SpecKit cases) is accepted as satisfying SC #3, or a formal keep/kill statement is appended to gate1-log.md before Phase 2 starts.

**Why human:** ROADMAP SC #3 uses the word "verdict." D-09 in CONTEXT.md explicitly says Phase 1 produces data gathering only and defers the verdict to Phase 2 after Pydantic models exist. The code followed D-09 correctly. Whether the ROADMAP criterion's "verdict" language was meant to be satisfied by Phase 1 observations alone is a product decision, not a code question.

**Suggested resolution:** The constitution observations show that the governed_by node preserves meaningful information (governance queryability, rationale paragraphs, principle hierarchy, cross-references) that constraint flattening loses. A one-line verdict could be added to gate1-log.md: "Preliminary verdict: constitution-as-node improves fidelity for SpecKit sources; formal ruling deferred to Phase 2 after Pydantic model validates the edge type implementation." This would close SC #3 without violating D-09.

#### 2. GSD granularity loss surface acceptability

**Test:** Read the "Known Loss Surface — GSD Granularity" section of test-specs/reports/gate1-log.md. Confirm whether the finding that one-node-per-phase produces 93% content loss on GSD sources is acceptable as a documented known issue for Phase 2, or whether it constitutes a Gate 1 failure.

**Expected:** The gate1-log already self-declares this as a "qualified PASS" — the field set is stable, but the granularity model needs Phase 2 revision. This disposition should be confirmed as acceptable before Phase 2 planning begins.

**Why human:** The GSD granularity finding is architecturally significant. It suggests PARS-01 ("one IR node per phase") cannot achieve the project's near-lossless round-trip goal, and the type enum will likely expand (spec, constitution, phase, plan, task, context, research). This is a schema architecture revision, not a Phase 2 incidental. Whether this is within acceptable Gate 1 scope or requires a Phase 1 addendum is a judgment call.

---

### Gaps Summary

No implementation gaps. All artifacts exist, are substantive, and are correctly wired. The two human verification items are not implementation failures — they are product-level decisions on:

1. Whether Phase 1 observations satisfy the ROADMAP "verdict" criterion for VALD-04 / SC #3, or whether a formal verdict line must be added before closing Phase 1.
2. Whether the GSD granularity qualified-pass disposition is accepted or requires additional Phase 1 work.

Both items already have clear paths to resolution that do not require new code. The automated work of Phase 1 is complete.

---

_Verified: 2026-03-27T21:00:00Z_
_Verifier: Claude (gsd-verifier)_
