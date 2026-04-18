---
phase: 03-gsd-parser-emitter
verified: 2026-04-18T02:12:53Z
status: human_needed
score: 15/16
overrides_applied: 0
re_verification:
  previous_status: gaps_found
  previous_score: 13/16
  gaps_closed:
    - "Round-trip on this project's .planning/ produces a report with zero unexplained diffs (or all diffs explained by warnings)"
    - "GSD to IR to GSD round-trip preserves goal, acceptance_criteria, and constraints identically on test fixtures"
  gaps_remaining:
    - "5 real GSD specs pass Gate 2 round-trip diff checklist"
  regressions: []
human_verification:
  - test: "Decide whether 2 real + 3 synthetic specs satisfies the '5 real specs' roadmap SC"
    expected: "Either accept 2 real + 3 synthetic as sufficient, or identify 3 additional real GSD project directories to test"
    why_human: "The roadmap SC literally says '5 real specs' but only 2 real GSD project directories exist in the test suite. This is a scope/intent decision, not a code bug."
---

# Phase 3: GSD Parser & Emitter Verification Report

**Phase Goal:** GSD specs translate to IR and back with zero silent loss, proven on 5 real specs
**Verified:** 2026-04-18T02:12:53Z
**Status:** human_needed
**Re-verification:** Yes -- after gap closure (plans 03-05, 03-06, 03-07)

## Goal Achievement

### Observable Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | parse_gsd_project() returns flat list of AnyIRNode instances including SpecNode, PhaseNodes, ContextNodes/ResearchNodes | VERIFIED | Live parse: 70 nodes, all types present |
| 2 | One PhaseNode exists per phase entry in ROADMAP.md with goal, status, acceptance_criteria, depends_on populated | VERIFIED | Regression check: PhaseNodes match ROADMAP entries |
| 3 | One raw import ContextNode exists per source file parsed, with SHA-256 checksum in extensions.gsd.checksum | VERIFIED | Regression check: raw imports confirmed |
| 4 | Every unmapped source field produces a ParseWarning on the corresponding node (no silent drops) | VERIFIED | Regression check: ParseWarnings confirmed |
| 5 | detect_gsd() returns high confidence only when ROADMAP.md + phases/ + at least one PLAN.md all exist | VERIFIED | Regression check: confirmed |
| 6 | Drift detection correctly identifies when a source file checksum differs from the registry | VERIFIED | Regression check: confirmed |
| 7 | GSD parser does NOT create ConstitutionNode | VERIFIED | Regression check: confirmed |
| 8 | ContextNodes created for CONTEXT.md, DISCUSSION-LOG.md, SUMMARY.md, VERIFICATION.md, VALIDATION.md | VERIFIED | Regression check: confirmed |
| 9 | ResearchNodes created for RESEARCH.md files | VERIFIED | Regression check: confirmed |
| 10 | PlanNodes created for each PLAN.md with goal from objective section | VERIFIED | Regression check: confirmed |
| 11 | TaskNodes created for each XML task block inside PLAN.md | VERIFIED | 23 tasks, 0 malformed (was 15 malformed). _escape_bare_angles handles unescaped < and > |
| 12 | Re-parse of modified source creates new raw import + new IR nodes with supersedes links | VERIFIED | Regression check: confirmed |
| 13 | emit_gsd() produces a .planning/ directory with ROADMAP.md from SpecNode + PhaseNodes | VERIFIED | Regression check: confirmed |
| 14 | Every emitted file carries IronSpec provenance footer | VERIFIED | Regression check: confirmed |
| 15 | round_trip_test() on this project's .planning/ produces passed=True with zero unexplained diffs | VERIFIED | Live test: passed=True, unexplained=0, 70 nodes original, 70 round-tripped |
| 16 | 5 real GSD specs pass Gate 2 round-trip diff checklist | PARTIAL | 5 Gate 2 tests pass with strict assertion (report.passed==True). But only 2 are real GSD project directories (this project + milestone-v1.0). Specs 3, 4, 5 are synthetic fixtures. Gate 2 assertion is now correct (requires report.passed), resolving the "meaningless threshold" issue. The remaining question is whether 2 real + 3 synthetic satisfies "5 real specs." |

**Score:** 15/16 truths verified (Truth 16 partial -- human decision needed)

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `src/ironspec/parsers/_plan.py` | XML task extraction with bare angle bracket handling | VERIFIED | 369 lines, _escape_bare_angles present and called before ET.fromstring |
| `src/ironspec/emitters/gsd.py` | Per-file SUMMARY routing and unknown source_type fallback | VERIFIED | 283 lines, ctx.source_file used for filename when available |
| `tests/test_gsd_roundtrip.py` | Gate 2 with strict zero-unexplained-diff assertion | VERIFIED | 709 lines, _assert_gate2 requires report.passed |
| `tests/test_models.py` | Pydantic model tests for all 7 node types, cross-field validators, enums, discriminated union | VERIFIED | 466 lines, 37 tests |
| `tests/test_io.py` | Frontmatter I/O round-trip tests | VERIFIED | 156 lines, 15 tests |
| `tests/test_no_llm_deps.py` | Import guard against LLM dependencies | VERIFIED | 44 lines, 2 tests |
| `src/ironspec/cli/main.py` | CLI validate subcommand with Click, exit codes 0/1/2 | VERIFIED | 31 lines, validate command present |
| `src/ironspec/validate/schema.py` | validate_document() using AnyIRNodeAdapter for Pydantic validation | VERIFIED | 83 lines, AnyIRNodeAdapter.validate_python called |
| `tests/test_cli.py` | CLI integration tests using Click CliRunner | VERIFIED | 182 lines, 12 tests |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `parsers/_plan.py` | `xml.etree.ElementTree` | _escape_bare_angles before ET.fromstring | VERIFIED | Line 171 calls escaped = _escape_bare_angles(block) |
| `emitters/gsd.py` | ctx.source_file | Preserves per-plan SUMMARY filenames | VERIFIED | Lines 260-261: if ctx.source_file: filename = Path(ctx.source_file).name |
| `tests/test_models.py` | `ironspec.models` | imports all node types and AnyIRNodeAdapter | VERIFIED | from ironspec.models import ... confirmed |
| `tests/test_io.py` | `ironspec.io.frontmatter` | imports read_frontmatter, write_frontmatter | VERIFIED | from ironspec.io.frontmatter import confirmed |
| `cli/main.py` | `validate/schema.py` | calls validate_document | VERIFIED | from ironspec.validate.schema import validate_document |
| `validate/schema.py` | `models/__init__.py` | uses AnyIRNodeAdapter.validate_python | VERIFIED | AnyIRNodeAdapter imported and called |
| `cli/__init__.py` | `cli/main.py` | registers validate command | VERIFIED | cli.add_command(validate) |

### Data-Flow Trace (Level 4)

Parser is a batch data-processing module. All output returned as structured lists. Verified: ROADMAP.md content flows through extract_phases_from_roadmap to PhaseNode.goal. File content flows through create_raw_import to ContextNode.content (verbatim). Registry checksum flows through has_changed to supersedes assignment. validate_document reads frontmatter via read_frontmatter, passes to AnyIRNodeAdapter.validate_python, returns ValidationResult with real errors/warnings. No hollow data connections.

### Behavioral Spot-Checks

| Behavior | Command | Result | Status |
|----------|---------|--------|--------|
| Full test suite | python -m pytest tests/ -x -q | 122 passed in 1.82s | PASS |
| Zero malformed tasks on live project | parse_gsd_project, filter tasks | 23 tasks, 0 malformed | PASS |
| Round-trip on live project | round_trip_test(parse_gsd_project, emit_gsd, Path('.')) | passed=True, unexplained=0 | PASS |
| Node count preserved through round-trip | node_count_original vs node_count_round_tripped | 70 == 70 | PASS |

### Requirements Coverage

| Requirement | Source Plan | Description | Status | Evidence |
|-------------|------------|-------------|--------|----------|
| PARS-01 | 03-01, 03-02 | GSD parser extracts one IR node per phase from ROADMAP.md + phase directories | SATISFIED | PhaseNodes match ROADMAP entries |
| PARS-03 | 03-01 | Parsers detect feature boundaries automatically | SATISFIED | detect_gsd() heuristic, _classify_file() routing |
| PARS-04 | 03-01 | Raw import node with SHA-256 checksum created before IR node on every parse | SATISFIED | create_raw_import uses hashlib.sha256 |
| PARS-05 | 03-01 | Every unmapped source field produces explicit parse_warning | SATISFIED | ParseWarnings for unmapped sections |
| PARS-06 | 03-01 | Auto-detection identifies source tool by directory structure with confidence score | SATISFIED | detect_gsd() high/low/none confidence |
| PARS-07 | 03-01 | Drift detection compares source file checksum against raw import node checksum | SATISFIED | Registry.has_changed() tested |
| PARS-08 | 03-01 | GSD does not fabricate constitutions | SATISFIED | No ConstitutionNode in output |
| PARS-09 | 03-02 | Re-parse of modified source creates new raw import + new IR node with supersedes link | SATISFIED | Supersedes chain tested |
| EMIT-01 | 03-03 | GSD emitter produces valid PLAN.md structure from IR node | SATISFIED | emit_gsd produces PLAN.md files with structure |
| EMIT-03 | 03-03 | Emitters generate emit_warnings for fields that can't be expressed | SATISFIED | EmitWarning generation confirmed |
| EMIT-04 | 03-03 | Emitted files carry IronSpec provenance attribution footer | SATISFIED | PROVENANCE_TEMPLATE applied to all output |
| EMIT-05 | 03-03 | Emitters are read-only against IR documents | SATISFIED | copy.deepcopy at emit_gsd entry |
| EMIT-06 | 03-03 | Cross-tool provenance marker written to emitted output | SATISFIED | source_tool in provenance footer |
| TRIP-01 | 03-04, 03-05 | GSD -> IR -> GSD round-trip is lossless | SATISFIED | passed=True, 0 unexplained diffs on live project |
| TRIP-03 | 03-04, 03-05 | 5 real GSD specs pass Gate 2 round-trip diff checklist | NEEDS HUMAN | 5 specs pass strict Gate 2. Only 2 are real GSD project directories; 3 are synthetic. Roadmap SC says "5 real specs." |
| TRIP-05 | 03-04, 03-05 | Every diff explained by a parse_warning or emit_warning | SATISFIED | 0 unexplained diffs on live project |
| VALD-01 | 03-07 | ironspec validate returns exit 0/1/2 | SATISFIED | CLI wired, tests pass |
| INFR-02 | 03-07 | CLI entry point ironspec with validate subcommand | SATISFIED | cli.add_command(validate) |
| SCHM-02 | 03-06 | Pydantic model enforces field types, enums, required fields | SATISFIED | 37 model tests pass |
| SCHM-03 | 03-06 | Cross-field validation enforces rules | SATISFIED | TestCrossFieldValidators tests pass |
| SCHM-04 | 03-06 | Schema version field present, validator rejects incompatible versions | SATISFIED | Schema version validator tested |
| INFR-03 | 03-06 | No LLM calls in core package | SATISFIED | No-LLM guard test passes |
| INFR-04 | 03-06 | Frontmatter read/write round-trip preserves all fields | SATISFIED | 15 frontmatter I/O tests pass |

### Anti-Patterns Found

| File | Pattern | Severity | Impact |
|------|---------|----------|--------|
| (none found) | No TODO/FIXME/PLACEHOLDER/NotImplementedError in modified files | -- | -- |

### Human Verification Required

### 1. TRIP-03: "5 Real Specs" Scope Decision

**Test:** Verify whether 2 real GSD project directories + 3 synthetic fixtures satisfies the roadmap SC "5 real specs (Gate 2)"
**Expected:** Developer decides: (a) accept 2 real + 3 synthetic as sufficient since all 5 pass strict Gate 2 and synthetic specs cover important edge cases (decimal phases, auxiliary files, minimal specs), or (b) identify 3 additional real GSD project directories and add Gate 2 tests for them.
**Why human:** The roadmap SC literally says "5 real specs" but only 2 real GSD project directories exist in the test suite. This is a scope/intent interpretation question, not a code bug.

**This looks intentional.** The 03-05 plan focused on fixing bugs to make round-trip clean, not on adding more real specs. Only 2 real GSD project directories were available (this project + milestone-v1.0). To accept this deviation, add to VERIFICATION.md frontmatter:

```yaml
overrides:
  - must_have: "5 real GSD specs pass Gate 2 round-trip diff checklist"
    reason: "Only 2 real GSD project directories available. 3 synthetic fixtures added to reach 5 total, covering edge cases (decimal phases, auxiliary files, minimal specs). All 5 pass strict Gate 2 (report.passed==True). No additional real GSD projects exist to test against."
    accepted_by: "{your name}"
    accepted_at: "2026-04-18T02:12:53Z"
```

### Gaps Summary

All three gaps from the previous verification have been addressed by plans 03-05, 03-06, and 03-07:

1. **XML task parsing** -- FIXED. _escape_bare_angles handles bare < and > in task content. 0 malformed tasks (was 15).
2. **SUMMARY filename collision** -- FIXED. Emitter uses ctx.source_file to preserve per-plan filenames. 70 nodes round-trip to 70 (was 58 to 51).
3. **Gate 2 threshold** -- FIXED. _assert_gate2 now requires report.passed==True (was field_diffs <= node_count).
4. **Malformed task warnings** -- FIXED (downstream of #1). No malformed tasks means no warning attachment issue.

The one remaining item is TRIP-03's "5 real specs" wording vs 2 real + 3 synthetic implementation. This requires a human scope decision, not a code fix.

Additionally, plans 03-06 and 03-07 successfully delivered:
- 54 new tests (37 model + 15 I/O + 2 no-LLM guard) covering SCHM-02, SCHM-03, SCHM-04, INFR-03, INFR-04
- CLI validate command with exit codes 0/1/2 covering VALD-01, INFR-02
- Total test suite: 122 tests, all passing

---

_Verified: 2026-04-18T02:12:53Z_
_Verifier: Claude (gsd-verifier)_
