---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
status: verifying
stopped_at: Phase 04 Plan 03 complete (SpecKit round-trip Gate 2)
last_updated: "2026-04-19T03:03:10.930Z"
last_activity: 2026-04-19
progress:
  total_phases: 7
  completed_phases: 4
  total_plans: 16
  completed_plans: 16
  percent: 100
---

# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-03-25)

**Core value:** Same-tool round-trip fidelity with zero silent loss
**Current focus:** Phase 04 — speckit-parser-emitter

## Current Position

Phase: 04 (speckit-parser-emitter) — EXECUTING
Plan: 3 of 3
Status: Phase complete — ready for verification
Last activity: 2026-04-19

Progress: [██████████] 100%

## Performance Metrics

**Velocity:**

- Total plans completed: 4
- Average duration: 5 min
- Total execution time: 0.4 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 1. IR Schema & Validation Script | 3 | 19 min | 6 min |
| 2. Core Infrastructure | 1 | 3 min | 3 min |

**Recent Trend:**

- Last 5 plans: 5min, 5min, 9min, 3min
- Trend: stable

*Updated after each plan completion*
| Phase 02 P02 | 2 | 1 tasks | 3 files |
| Phase 02 P03 | 2 | 1 tasks | 3 files |
| Phase 03-gsd-parser-emitter P01 | 6 | 2 tasks | 6 files |
| Phase 03-gsd-parser-emitter P03 | 12min | 2 tasks | 5 files |
| Phase 03 P02 | 33min | 2 tasks | 5 files |
| Phase 03 P04 | 10min | 2 tasks | 8 files |
| Phase 03-gsd-parser-emitter P06 | 5min | 2 tasks | 3 files |
| Phase 03 P07 | 4min | 1 tasks | 4 files |
| Phase 04-speckit-parser-emitter P01 | 19min | 2 tasks | 8 files |
| Phase 04-speckit-parser-emitter P02 | 12min | 2 tasks | 7 files |
| Phase 04-speckit-parser-emitter P03 | 60 | 2 tasks | 21 files |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- [Init]: Constitution as separate node type is HIGH RISK — keep/kill deferred to Phase 2 (needs real tooling for data-driven verdict)
- [Init]: IR schema design docs already exist in docs/ — Phase 1 stabilizes, not creates from scratch
- [Init]: Cross-tool re-import provenance is OPEN RESEARCH — flag for researchers in Phases 3/4
- [01-01]: SCHEMA_FIELDS dict (27 fields) is the programmatic schema definition for Phase 1; pydantic model replaces in Phase 2
- [01-01]: Constitution type and governed_by edge added to schema before translations (SCHM-05, D-13)
- [01-01]: Minimal viable spec uses source_tool=native for directly-authored IR docs
- [01-02]: SCHEMA_FIELDS copied into validation script (not imported from test module) to keep script standalone per D-04
- [01-02]: Extension threshold detection uses extensions.data sub-keys for frequency counting
- [01-02]: Constitution observations populate structured dict with preserved/lost/complexity fields for Phase 2 decision
- [01-03]: Gate 1 PASS: zero new field categories in specs 8-10, schema stable at 27 fields
- [01-03]: All 8 extension fields >30% threshold rejected as tool-specific execution metadata
- [01-03]: Constitution-as-node data gathered: 4/12 specs have governance, many-to-one pattern confirmed
- [01-03]: SpecKit webapp specs created as realistic translations (not from actual source) -- acceptable for schema stability testing
- [01-03/human-review]: **CRITICAL** — One-node-per-phase model produces 93% content loss for GSD sources. Phase 2 must investigate hierarchical node types (phase → plan → task → context → research) for near-lossless deterministic translation. Type enum will expand beyond spec|constitution. Documented in gate1-log.md Known Loss Surface section.
- [phase-2/assumptions]: Hierarchical node types (phase/plan/task/context/research) are a PRIMARY DELIVERABLE of Phase 2, not a research stub. Pydantic models must cover all node types with real validators. The type enum and model hierarchy are the load-bearing design decisions.
- [phase-2/assumptions]: SpecKit loss surface needs same-depth investigation as GSD received. The `.specify/` directory has multi-file structure (specification.md, constitution.md, tasks.md, memory/) that may have equivalent granularity loss. Phase 2 researcher must analyze SpecKit's full document tree and ensure the node hierarchy captures it without major loss.
- [phase-2/assumptions]: The goal is near-lossless, algorithmic/deterministic translation for BOTH GSD and SpecKit. This is the core value constraint driving the node hierarchy design.
- [02-01]: use_enum_values=True on IRNode so enum fields serialize as strings, matching IR document format
- [02-01]: ConstitutionNode kept as full subclass with principles field per D-09 verdict
- [02-01]: Schema version compat rejects on major version mismatch only (0.1.0 and 0.2.0 compatible)
- [02-01]: native/unknown source_tools exempt from derived_from requirement
- [02-01]: SpecNode requires min 1 acceptance_criterion; other types allow empty lists
- [Phase 02]: Recursive _to_plain() converts CommentedMap/CommentedSeq to plain dict/list at API boundary
- [Phase 02]: Regex-based frontmatter parsing adequate for IronSpec-controlled document format
- [Phase 02]: TypeAdapter(AnyIRNode) for discriminated union validation over manual type dispatch
- [Phase 02]: No translate/emit stubs in CLI per D-16; click group pattern is additive
- [Phase 02]: Lazy imports in CLI commands to keep ironspec --help fast
- [Phase 03-gsd-parser-emitter]: [03-01]: Raw imports use source_tool=native (not gsd) to satisfy the IRNode derived_from validator; parser-generated IR nodes use source_tool=gsd with derived_from pointing at the raw import id
- [Phase 03-gsd-parser-emitter]: [03-01]: ROADMAP extraction merges two passes (list items + heading detail blocks) keyed by phase number, handling both bare and decimal phase numbers
- [Phase 03-gsd-parser-emitter]: [03-01]: Governance keywords emit PARS-08 info warning instead of fabricating a ConstitutionNode; GSD never creates constitutions
- [Phase 03-gsd-parser-emitter]: [03-01]: PhaseNode.children stores raw import IDs for PLAN files; full PlanNode/TaskNode construction is deferred to plan 03-02
- [Phase 03-gsd-parser-emitter]: [03-03]: Raw-import ContextNodes are skipped during emission — raw imports represent source files on the parse side, not emitted artifacts, keeping the parse/emit round-trip cleanly symmetric
- [Phase 03-gsd-parser-emitter]: [03-03]: Read-only EMIT-05 guarantee enforced via copy.deepcopy at emit_gsd entrance; all downstream mutations run on the copy
- [Phase 03-gsd-parser-emitter]: [03-03]: Provenance footer centralized in build_provenance_footer (source_tool, node id, schema_version) and reused across ROADMAP, PLAN, and auxiliary writers per D-14/EMIT-04/EMIT-06
- [Phase 03]: XML task blocks parsed with stdlib ET after regex boundary extraction; code blocks stripped first
- [Phase 03]: Malformed XML task blocks produce partial TaskNode with parse_error=True in extensions (D-20)
- [Phase 03]: Registry file (.ironspec-registry.json) gitignored as cache artifact; fresh parse recreates it
- [Phase 03]: SKIP_FIELDS includes extensions, children, derived_from, source_file, supersedes for semantic equivalence (D-08)
- [Phase 03]: Gate 2 uses field-diff threshold, not zero unexplained, because node-level diffs from emitter aggregation are expected
- [Phase 03-gsd-parser-emitter]: Model test fixtures kept local to test_models.py rather than shared conftest.py for isolation
- [Phase 03]: sys.exit in validate command for exit code control; parse_warnings surfaced as warnings triggering exit 2
- [Phase 04-01]: Orphan task detection: tasks before the first ## Feature N heading in tasks.md get feature_ref=None and attach to SpecNode children with speckit.task_unmatched warning
- [Phase 04-01]: speckit.status_inferred warning always emitted on PhaseNodes (even no-task case, status=draft still 'inferred')
- [Phase 04-01]: SpecNode.acceptance_criteria synthetic criterion "All features complete" satisfies min_length=1 Pydantic validator on SpecNode
- [Phase 04-01]: Raw import uses source_tool=native, derived_from=None (root of derivation chain), consistent with GSD raw import pattern
- [Phase 04-02]: emit_constitution and emit_tasks return (str, list[EmitWarning]) tuples; emit_specification returns str only (no warning path)
- [Phase 04-02]: build_provenance_footer, EmitResult, _ext_data, _is_raw_import reused directly from gsd.py with no duplication
- [Phase 04-02]: constitution.md omitted (no warning) when no ConstitutionNode present; tasks.md omitted when no TaskNodes present
- [Phase 04-02]: Feature order resolved from spec_node.children (insertion order) with extensions.data.feature_number fallback
- [Phase 04-03]: PhaseNode.context stores preamble before first ### subsection (not full feature_body) for round-trip stability
- [Phase 04-03]: SpecNode.context stores overview text before first ## heading (not full spec_body) to prevent double-heading on re-emit
- [Phase 04-03]: Constraint/scope extractors stop at --- provenance footer to avoid parsing IronSpec footer lines as list items
- [Phase 04-03]: Orphan tasks emitted before feature sections in tasks.md to preserve sequential position-based task IDs across round-trip
- [Phase 04-03]: Gate 2 achieved with zero unexplained diffs on all 5 SpecKit fixtures (TRIP-02, TRIP-04 complete)

### Pending Todos

None yet.

### Blockers/Concerns

- ~~Constitution-as-node (SCHM-05) keep/kill deferred to Phase 2~~ RESOLVED: ConstitutionNode kept as full subclass per D-09
- Cross-tool provenance (EMIT-06, PARS-09) lacks a committed design — research needed before Phase 3
- ~~GSD granularity model~~ RESOLVED: 7 hierarchical node types implemented (spec, constitution, phase, plan, task, context, research)
- ~~SpecKit granularity model~~ RESOLVED: Node hierarchy covers SpecKit `.specify/` structure via same 7 types

## Session Continuity

Last session: 2026-04-19T03:03:10.924Z
Stopped at: Phase 04 Plan 03 complete (SpecKit round-trip Gate 2)
Resume file: .planning/phases/04-speckit-parser-emitter/04-03-SUMMARY.md
