# Roadmap: IronSpec

## Overview

IronSpec delivers a canonical IR for spec-driven development artifacts across two
load-bearing milestones (schema stabilization, translation layer) and two
integration milestones (vault wiring, final validation). The IR schema is designed
iteratively against real specs before any parser code is written. GSD and SpecKit
parsers are independent and parallelizable. Every phase gates on observable
fidelity criteria, not task completion.

## Milestones

- **M1: Foundation** - Phases 1-2 (schema + core infra)
- **M2: Translation Layer** - Phases 3-4 (parsers/emitters, parallelizable)
- **M3: Vault Integration** - Phases 5-6 (DAG wiring + skill)
- **M4: Validation** - Phase 7 (Gate 3 stranger specs)

## Phases

**Phase Numbering:**
- Integer phases (1, 2, 3): Planned milestone work
- Decimal phases (2.1, 2.2): Urgent insertions (marked with INSERTED)

Decimal phases appear between their surrounding integers in numeric order.

- [x] **Phase 1: IR Schema & Validation Script** - Stabilize the canonical schema against real specs with iterative validation (completed 2026-03-27)
- [x] **Phase 2: Core Infrastructure** - Python package, Pydantic models, CLI, and validation command (completed 2026-03-30)
- [ ] **Phase 3: GSD Parser & Emitter** - Parse GSD specs to IR and emit back with zero silent loss
- [x] **Phase 4: SpecKit Parser & Emitter** - Parse SpecKit specs to IR and emit back with zero silent loss (completed 2026-04-19)
- [ ] **Phase 5: Vault DAG Wiring** - File IR nodes into Obsidian vault with relationship edges and Dataview queries
- [ ] **Phase 6: Claude Code Skill** - spec-translate skill with vault boundary enforcement and session reporting
- [ ] **Phase 7: Gate 3 Validation** - Stranger spec validation proving pipeline stability

## Phase Details

### Phase 1: IR Schema & Validation Script
**Goal**: Schema is stable enough that manual translation of 10 real specs introduces no new field categories in the final 3
**Depends on**: Nothing (first phase)
**Requirements**: SCHM-01, SCHM-05, SCHM-06, VALD-02, VALD-03, VALD-04, VALD-05
**Success Criteria** (what must be TRUE):
  1. IR schema defines every field with type and required/optional/recommended status, justified by real spec data
  2. Validation script reports field coverage (mapped, warned, unmapped, extensions) when run against a spec
  3. Constitution-as-node fidelity has been compared against constraint flattening with a documented verdict
  4. 10 real specs have been manually translated to IR with zero new field categories in the final 3 (Gate 1)
  5. Extension fields crossing the >30% appearance threshold are flagged by the validation script
**Plans:** 3 plans

Plans:
- [x] 01-01-PLAN.md -- Schema refinement, test infrastructure, and initial translated specs
- [x] 01-02-PLAN.md -- Validation script implementation (coverage, extensions, constitution observations)
- [x] 01-03-PLAN.md -- Gate 1 execution (remaining specs, batch validation, reports, human review)

> **HIGH RISK: Constitution as separate node type.** SCHM-05 adds `type: spec | constitution`
> with `governed_by` edges. VALD-04 explicitly tests whether this improves fidelity over
> constraint flattening. If it does not demonstrably improve round-trip fidelity during
> this phase, drop it and revert to constraints-only with documented loss.

> **Note:** Phase 1 is iterative. Existing design docs in `docs/` (ir-schema.md,
> parser-gsd.md, parser-speckit.md, emitters.md, validation-protocol.md) are the starting
> point. This phase stabilizes and validates what is written, not starting from scratch.

### Phase 2: Core Infrastructure
**Goal**: A working Python package with Pydantic-enforced IR models and a CLI validation command
**Depends on**: Phase 1
**Requirements**: SCHM-02, SCHM-03, SCHM-04, VALD-01, INFR-01, INFR-02, INFR-03, INFR-04
**Success Criteria** (what must be TRUE):
  1. `pip install -e .` installs the `ironspec` package and `ironspec` CLI entry point is available
  2. `ironspec validate <file>` returns exit 0 for valid IR docs, exit 1 for errors, exit 2 for warnings
  3. Pydantic model rejects documents with missing required fields, wrong types, or invalid enums
  4. Cross-field validation catches rule violations (e.g., blocked_by required when status=blocked)
  5. Frontmatter read/write round-trip preserves all fields exactly
**Plans:** 3/3 plans complete

Plans:
- [x] 02-01-PLAN.md -- Package scaffold, Pydantic models for all 7 node types, and test infrastructure
- [x] 02-02-PLAN.md -- Frontmatter I/O module with round-trip preservation
- [x] 02-03-PLAN.md -- CLI validation command wiring with exit codes

> **HEAVY VALIDATION focus.** Loss tracking is a primary feature of the infrastructure,
> not a utility. The warning system (parse_warnings, emit_warnings) is load-bearing
> for every downstream phase.

### Phase 3: GSD Parser & Emitter
**Goal**: GSD specs translate to IR and back with zero silent loss, proven on 5 real specs
**Depends on**: Phase 2
**Requirements**: PARS-01, PARS-03, PARS-04, PARS-05, PARS-06, PARS-07, PARS-08, PARS-09, EMIT-01, EMIT-03, EMIT-04, EMIT-05, EMIT-06, TRIP-01, TRIP-03, TRIP-05
**Success Criteria** (what must be TRUE):
  1. GSD parser extracts one IR node per phase from ROADMAP.md + phase directories with automatic feature boundary detection
  2. Every unmapped source field produces an explicit parse_warning (zero silent drops)
  3. GSD emitter produces valid PLAN.md structure from IR with provenance footer
  4. `GSD -> IR -> GSD` round-trip is lossless for goal, acceptance_criteria, and constraints on 5 real specs (Gate 2)
  5. Every diff between original and round-tripped spec is explained by a parse_warning or emit_warning
**Plans:** 4 plans

Plans:
- [x] 03-01-PLAN.md -- Parser core: ROADMAP.md parsing, phase directory walking, raw imports, auto-detection, drift detection
- [x] 03-02-PLAN.md -- PLAN.md parsing with XML task extraction, PlanNode/TaskNode creation, supersedes chain
- [x] 03-03-PLAN.md -- GSD emitter: ROADMAP.md + PLAN.md reconstruction with provenance footers
- [x] 03-04-PLAN.md -- Round-trip test harness and Gate 2 execution on 5 real GSD specs

> Cross-tool re-import provenance assigned to Phase 5 (success criterion 6).
> See PARS-09 (supersedes chain) and EMIT-06 (cross-tool provenance marker).

### Phase 4: SpecKit Parser & Emitter
**Goal**: SpecKit specs translate to IR and back with zero silent loss, proven on 5 real specs
**Depends on**: Phase 2 (independent of Phase 3 -- can parallelize)
**Requirements**: PARS-02, EMIT-02, TRIP-02, TRIP-04
**Success Criteria** (what must be TRUE):
  1. SpecKit parser extracts one IR node per feature from .specify/ structure
  2. SpecKit emitter produces valid .specify/ structure from IR with provenance footer
  3. `SpecKit -> IR -> SpecKit` round-trip is lossless on 5 real specs (Gate 2)
  4. Constitution node created from SpecKit constitution.md (if constitution-as-node survived Phase 1)
**Plans:** 3/3 plans complete

Plans:
- [x] 04-01-PLAN.md -- SpecKit parser: .specify/ directory walking, feature extraction, ConstitutionNode, task correlation
- [x] 04-02-PLAN.md -- SpecKit emitter: .specify/ directory reconstruction with provenance footers
- [x] 04-03-PLAN.md -- Synthetic Gate 2 fixtures and round-trip testing on 5 specs

### Phase 5: Vault DAG Wiring
**Goal**: IR nodes live in an Obsidian vault as a queryable DAG with correct relationship edges
**Depends on**: Phase 3 and Phase 4
**Requirements**: VALT-01, VALT-02, VALT-03, VALT-04, VALT-05, VALT-06, VALT-07, VALT-08
**Success Criteria** (what must be TRUE):
  1. Raw imports, IR specs, and constitution nodes are filed to correct vault paths
  2. Wikilinks exist for all relationship edges (depends_on, derived_from, governed_by, supersedes, related)
  3. Stubs generated for missing dependency targets (no broken links)
  4. `assert_vault_access` prevents any write outside `$VAULT_PATH/specs/`
  5. 25+ Dataview queries return correct results against a populated test vault
  6. Cross-tool re-import provenance: `GSD -> IR -> SpecKit -> edit -> re-parse` produces lineage back to original GSD-derived IR node via supersedes chain and cross-tool provenance markers (resolves PARS-09/EMIT-06 open research question)
**Plans:** 4 plans

Plans:
- [x] 05-01-PLAN.md -- Model extension (origin_id), provenance footer parser, GSD convention file parser, cross-tool provenance integration into both parsers
- [x] 05-02-PLAN.md -- Vault writer core: path routing, boundary enforcement, wikilinks, stubs, warning reports
- [x] 05-03-PLAN.md -- Static test vault fixtures, 25+ Dataview query tests, CLI vault write command
- [x] 05-04-PLAN.md -- ConstitutionNode emit support for GSD emitter (bidirectional convention mapping)

### Phase 6: Claude Code Skill
**Goal**: spec-translate skill runs end-to-end from foreign spec to vault node without manual intervention
**Depends on**: Phase 5
**Requirements**: SKLL-01, SKLL-02, SKLL-03, SKLL-04, SKLL-05
**Success Criteria** (what must be TRUE):
  1. `/spec-translate <path>` is installable and runnable as a Claude Code skill
  2. Skill completes full pipeline (parse -> validate -> vault write) without manual intervention
  3. `--dry-run` mode parses and validates without writing to vault
  4. Session report filed to vault on every run; crash report filed on failure with no partial state
**Plans:** 2 plans

Plans:
- [x] 06-01-PLAN.md -- ironspec translate CLI command with pipeline orchestration, dry-run, session/crash reports, and integration tests (2026-04-19)
- [x] 06-02-PLAN.md -- Claude Code SKILL.md wrapper with LLM escalation handling and human verification (2026-04-19)

### Phase 7: Gate 3 Validation
**Goal**: Pipeline stability proven on stranger specs with no new warning categories
**Depends on**: Phase 6
**Requirements**: GATE-01, GATE-02, GATE-03, GATE-04
**Success Criteria** (what must be TRUE):
  1. 10 stranger specs parsed with zero crashes
  2. Two consecutive clean batches (20 total) produce no new warning categories
  3. Known loss surface documented and reviewed
  4. Schema version bumped to 1.0.0
**Plans:** 3 plans

Plans:
- [ ] 07-01-PLAN.md -- Batch execution script, stranger spec collection, and Batch 1 execution
- [ ] 07-02-PLAN.md -- Batch 2 execution, loss surface documentation, and human review
- [ ] 07-03-PLAN.md -- Schema 1.0.0 bump, CHANGELOG, fixture updates, and test suite cleanup

## Progress

**Execution Order:**
Phases execute in numeric order. Phases 3 and 4 are independent and can be parallelized.

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 1. IR Schema & Validation Script | 3/3 | Complete | 2026-03-27 |
| 2. Core Infrastructure | 3/3 | Complete   | 2026-03-30 |
| 3. GSD Parser & Emitter | 4/4 | Complete | 2026-04-18 |
| 4. SpecKit Parser & Emitter | 3/3 | Complete   | 2026-04-19 |
| 5. Vault DAG Wiring | 0/4 | Not started | - |
| 6. Claude Code Skill | 0/2 | Not started | - |
| 7. Gate 3 Validation | 0/3 | Not started | - |
