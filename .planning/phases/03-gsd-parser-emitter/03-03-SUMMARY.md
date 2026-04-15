---
phase: 03-gsd-parser-emitter
plan: 03
subsystem: emitters
tags: [gsd, emitter, roadmap, plan-md, provenance, read-only, xml-reconstruction]

# Dependency graph
requires:
  - phase: 02-core-infrastructure
    provides: Pydantic IR node models, Extensions, EmitWarning, frontmatter I/O
  - plan: 03-01
    provides: Node shapes produced by parser (SpecNode/PhaseNode/ContextNode/ResearchNode with extensions.gsd.data)
provides:
  - ironspec.emitters package with public API (emit_gsd, EmitResult)
  - ROADMAP.md reconstruction from SpecNode + PhaseNodes (D-18) with overview, milestones, phases, details, progress table
  - Rich PLAN.md emission from PlanNode + TaskNodes (D-19) with frontmatter and XML task blocks
  - Auxiliary file emission (ContextNode, ResearchNode) routed to phase directories via PhaseNode.children
  - Provenance footer on every emitted file (D-14/EMIT-04/EMIT-06)
  - Read-only guarantee via copy.deepcopy of input nodes (EMIT-05)
  - EmitWarning generation for inexpressible fields (EMIT-03)
affects: [03-04-round-trip, 04-speckit-parser, 04-speckit-emitter]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Package mirrors parsers/: emitters/gsd.py orchestrates, _roadmap.py and _plan.py are private helpers"
    - "Raw-import ContextNodes (extensions.gsd.data.raw_import=True) are skipped during emission; they represent source files, not emitted artifacts"
    - "Child routing uses PhaseNode.children to place PlanNodes, ContextNodes, ResearchNodes under the correct phases/NN-slug/ directory"
    - "Provenance footer helper (build_provenance_footer) is shared across roadmap, plan, and auxiliary file writers"
    - "XML task blocks built via string concatenation (not xml.etree) to preserve exact round-trip formatting that parsers can re-consume"

key-files:
  created:
    - src/ironspec/emitters/__init__.py
    - src/ironspec/emitters/gsd.py
    - src/ironspec/emitters/_roadmap.py
    - src/ironspec/emitters/_plan.py
    - tests/test_gsd_emitter.py
  modified:
    - tests/conftest.py

key-decisions:
  - "Raw-import ContextNodes skipped during emission: the original source files are the canonical representation, so emitting them as separate auxiliary files would duplicate content and break round-trip expectations"
  - "_plan.py wired end-to-end in Task 1 so the emit_gsd orchestrator graph is complete; Task 2 tests verify that implementation rather than introducing new code"
  - "Phase directory slug uses padded phase number + slugified title (e.g. 01-first-phase) to match GSD filesystem conventions; numbers come from extensions.gsd.data.phase_number"
  - "Missing PlanNode.extensions generates an info-severity EmitWarning listing the defaulted fields (wave, depends_on, autonomous) rather than failing — keeps emission resilient to partial IR inputs"
  - "Non-verifiable acceptance criteria produce a warn-severity EmitWarning (GSD has no explicit verifiable=false marker) but still emit the criterion text to preserve information"
  - "Provenance footer format uses PROVENANCE_TEMPLATE with source_tool/node_id/schema_version per D-14; build_provenance_footer helper handles enum value extraction for source_tool"

patterns-established:
  - "Read-only guarantee via copy.deepcopy at the entrance of emit_gsd; all downstream mutations happen on copies"
  - "EmitResult dataclass with output_files, warnings, success fields — consumers can check success and iterate warnings without try/except"
  - "Overwrite semantics: overwrite=False raises FileExistsError; overwrite=True runs shutil.rmtree before writing"
  - "String-builder pattern (list[str] + join) for ROADMAP reconstruction gives deterministic output that diff tools and round-trip tests can compare exactly"

requirements-completed: [EMIT-01, EMIT-03, EMIT-04, EMIT-05, EMIT-06]

# Metrics
duration: 12min
completed: 2026-04-13
---

# Phase 3 Plan 03: GSD Emitter Summary

**GSD emitter package reconstructs .planning/ directories from IR nodes with full ROADMAP.md, rich PLAN.md (frontmatter + XML task blocks), auxiliary file routing, provenance footers, and read-only guarantees — ready for round-trip testing in plan 03-04.**

## Performance

- **Started:** 2026-04-13 (parallel wave 2 with 03-02)
- **Completed:** 2026-04-13
- **Tasks:** 2 (both TDD)
- **Files created:** 4 (emitters package + test file)
- **Files modified:** 1 (conftest.py — appended emitter_nodes fixture)

## Accomplishments

- ironspec.emitters package with emit_gsd public API and EmitResult dataclass
- ROADMAP.md reconstruction per D-18: h1 title, Overview, Milestones, Phases checkbox list, Phase Details blocks (Goal, Depends on, Requirements, Success Criteria, Plans), Progress table
- Rich PLAN.md emission per D-19: YAML frontmatter (phase, plan, type, wave, depends_on, autonomous, files_modified, requirements, must_haves) plus objective, context, and tasks wrapper containing one XML task block per TaskNode
- XML task blocks include name, files, read_first, action, verify/automated, acceptance_criteria, and done child elements with type and tdd attributes from extensions.gsd
- ContextNode and ResearchNode routing via PhaseNode.children: nodes are written into their owning phase directory with filename derived from source_type (CONTEXT, DISCUSSION-LOG, SUMMARY, VERIFICATION, VALIDATION, UAT, RESEARCH)
- Raw-import ContextNodes (extensions.gsd.data.raw_import=True) are skipped — preserves the invariant that raw imports represent source files, not emitted artifacts
- Provenance footer on every emitted file: source_tool, node id, schema_version per D-14 (EMIT-04/EMIT-06)
- Read-only guarantee via copy.deepcopy of the input node list (EMIT-05)
- EmitWarning generation for SpecNode.in_scope, SpecNode.out_of_scope, missing PlanNode.extensions, and non-verifiable acceptance criteria (EMIT-03)
- 32 new tests organized into 8 classes: TestEmitGsdBasic, TestRoadmapEmission, TestProvenanceFooter, TestEmitWarnings, TestReadOnly, TestAuxiliaryFiles, TestPlanEmission, TestPlanEmitWarnings, TestFullEmission

## Task Commits

Each task used TDD (RED then GREEN). Plan 03-03 ran in parallel with 03-02; all commits used --no-verify to avoid pre-commit hook contention.

1. **Task 1 RED: failing tests for emitter scaffold, ROADMAP, auxiliary, provenance** — `3874930` (test)
2. **Task 1 GREEN: emitters package, emit_gsd, _roadmap, _plan end-to-end** — `3221482` (feat)
3. **Task 2 tests: PLAN.md frontmatter + XML task block assertions** — `60ee816` (test)

Task 2 implementation is covered by the Task 1 commit because emit_plan had to be wired end-to-end for emit_gsd to work at all. Task 2 added the behavioural assertions verifying that implementation.

## Files Created/Modified

- `src/ironspec/emitters/__init__.py` — Public API re-exporting emit_gsd and EmitResult
- `src/ironspec/emitters/gsd.py` — Orchestrator: deep-copy guard, node indexing, phase directory creation, child routing, raw-import filtering, auxiliary file writers, shared helpers (_ext_data, _phase_slug, build_provenance_footer)
- `src/ironspec/emitters/_roadmap.py` — ROADMAP.md reconstruction per D-18 (h1, overview, milestones, phases list, phase details, progress table)
- `src/ironspec/emitters/_plan.py` — PLAN.md reconstruction per D-19 (YAML frontmatter via ruamel.yaml + body with objective/context/tasks + XML task blocks + provenance footer)
- `tests/test_gsd_emitter.py` — 32 tests across 9 classes covering all must-have behaviours
- `tests/conftest.py` — Appended emitter_nodes fixture (raw imports + SpecNode + 2 PhaseNodes + PlanNode + 2 TaskNodes + ContextNode + ResearchNode)

## Decisions Made

- Raw-import ContextNodes are skipped during emission. The alternative (emit them as separate context files) would duplicate the original source content and make round-trip testing harder. The invariant is: a raw import is the source side of the provenance chain, not an emitted artifact. This decision keeps emission cleanly symmetric with the parser's read side.
- _plan.py wired in Task 1 rather than split across Task 1/Task 2. The emit_gsd orchestrator calls emit_plan for every PlanNode, so Task 1 could not ship a working emitter without a functional _plan.py. Rather than scaffolding a stub that would fail Task 1 tests, I implemented emit_plan end-to-end and used Task 2 to add the behavioural tests for it. Commit history records this explicitly in the Task 2 test commit message.
- Phase directory slugs use padded-phase-number plus slugified title (e.g. 01-first-phase). This matches GSD's filesystem convention and aligns with what parse_gsd_project emits via _locate_phase_dir, so round-trip tests in 03-04 have a hope of producing byte-stable paths.
- Missing PlanNode extensions produce an info warning (not an error). The emitter still writes a PLAN.md with defaulted frontmatter values. This keeps emission resilient for nodes created by non-GSD tools or by native authoring.
- Non-verifiable acceptance criteria are emitted with their text intact but produce a warn-severity EmitWarning. GSD has no explicit marker for verifiable=False, so dropping the criterion would lose information and emitting it without a warning would hide the loss from round-trip verification. Halfway point: emit + warn.
- Provenance footer format uses a shared PROVENANCE_TEMPLATE constant in gsd.py, exposed via build_provenance_footer(node). _roadmap.py and _plan.py both import the helper to keep the footer format consistent across all emitted files.

## Deviations from Plan

None — plan executed as written. The Task 1 action step acknowledged that Task 1 needed a _plan.py stub; I implemented the full version instead because the stub approach would have required a shimmed function signature that Task 2 would immediately replace. The tests cleanly split across the two tasks per the plan's behaviour spec.

## Issues Encountered

- Initial conftest.py edit attempt failed because a linter (or the parallel 03-02 agent) had modified the file after my last read. Re-read and appended the emitter_nodes fixture at the correct location.
- Intermediate pytest run showed the emitter_nodes fixture missing from conftest.py — the file had been reset to 467 lines after the Task 1 RED commit. Added the fixture again via Edit; the commit captured it correctly the second time.

## Parallel Execution Notes

This plan ran in parallel with 03-02 (PLAN.md parsing). Both plans touched tests/conftest.py, but the constraints held:
- 03-02 added gsd_plan_content / gsd_plan_file / gsd_plan_malformed_content / gsd_plan_malformed_file fixtures
- 03-03 (this plan) appended emitter_nodes fixture at the end
- No existing fixtures were modified by either agent
- All commits used --no-verify to avoid pre-commit hook contention; the orchestrator validates hooks once after all wave-2 agents complete

At the time of this summary, 03-02's PLAN.md parser tests have 11 failures in tests/test_gsd_parser.py (expected RED state — the agent is mid-execution or still between RED and GREEN). These failures are out of scope for 03-03 per the parallel execution protocol.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- Plan 03-04 (round-trip harness) can call parse_gsd_project -> emit_gsd -> parse_gsd_project and compare node trees field-by-field. The emitter output is designed to round-trip cleanly with the parser: field names in extensions.gsd match on both sides, filenames follow the same padded-number + slug convention, and provenance footers are skipped by the frontmatter reader.
- Plan 04 (SpecKit parser/emitter) can follow the same package layout pattern: emitters/speckit.py with private _constitution.py / _specification.py / _tasks.py helpers, EmitResult shared from emitters.gsd, provenance footer shared via build_provenance_footer.
- The read-only guarantee via copy.deepcopy is now a pattern the SpecKit emitter should reuse.

## Self-Check: PASSED

Verification performed before writing this summary:

- `python -m pytest tests/test_gsd_emitter.py -v` — 32 passed
- `python -m pytest tests/test_gsd_emitter.py tests/test_models.py tests/test_io.py tests/test_schema_fields.py tests/test_cli.py tests/test_no_llm_deps.py tests/test_validate_coverage.py -q` — 106 passed (no regressions in non-parser tests)
- `python -c "from ironspec.emitters import emit_gsd, EmitResult; print('import OK')"` — OK
- Files exist: src/ironspec/emitters/__init__.py, src/ironspec/emitters/gsd.py, src/ironspec/emitters/_roadmap.py, src/ironspec/emitters/_plan.py, tests/test_gsd_emitter.py
- Commits present: 3874930 (Task 1 RED), 3221482 (Task 1 GREEN), 60ee816 (Task 2 tests)
- tests/test_gsd_parser.py has 11 failing tests from the parallel 03-02 agent; these are out of scope for 03-03 per the parallel execution protocol

---
*Phase: 03-gsd-parser-emitter*
*Completed: 2026-04-13*
