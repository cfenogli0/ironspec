# Phase 7: Gate 3 Validation - Context

**Gathered:** 2026-04-19
**Status:** Ready for planning

<domain>
## Phase Boundary

Prove pipeline stability on stranger specs -- real-world projects the pipeline has never seen, from different domains than development fixtures. Two consecutive clean batches of 10 specs each (20 unique total) must produce no new warning patterns. Known loss surface documented and reviewed. Schema version bumped to 1.0.0 with clean break from 0.x.

</domain>

<decisions>
## Implementation Decisions

### Stranger spec sourcing
- **D-01:** All stranger specs come from real open-source projects. No synthetic fixtures.
- **D-02:** Both tools equally -- ~5 GSD specs + ~5 SpecKit specs per batch.
- **D-03:** "Stranger" means never used in any IronSpec test/fixture AND from different project domains than those used during development. No spec-translation tools, no similar CLI projects.
- **D-04:** SpecKit specs sourced from other people's real open-source SpecKit projects.

### Batch protocol & pass criteria
- **D-05:** Two consecutive batches use 10 + 10 different specs (20 unique stranger specs total). No overlap between batches.
- **D-06:** "New warning category" = a fundamentally new warning pattern. Parameterized codes like `gsd.unmapped_section.{X}` firing with new values are fine (the pattern already exists). Only a novel warning pattern that doesn't match any existing code structure fails the gate.
- **D-07:** Parser crashes on first contact are expected and acceptable. Fix the parser, re-run the batch. Gate passes if the final run is clean with no new warning patterns. Fixes must not introduce new warning patterns.

### Loss surface documentation
- **D-08:** High-level categories grouping warnings by theme (structural loss, metadata loss, formatting loss) with examples. Not per-warning-code exhaustive breakdown.
- **D-09:** Lives in the repo as `docs/loss-surface.md`. Versioned with the code, available to package users. No vault copy.
- **D-10:** Human review required before gate passes. Gate 3 does not pass until the loss surface doc is approved as acceptable.

### Schema 1.0.0 bump
- **D-11:** Clean break from 0.x. Validator rejects 0.x documents. Old documents must be re-imported from raw imports.
- **D-12:** Bump includes: changelog (CHANGELOG.md summarizing 1.0.0 stability guarantee), validator version check update (accept 1.x.x, reject 0.x.x), and field audit (review optional/required status before locking).
- **D-13:** Additional scope at Claude's discretion based on codebase state at bump time (e.g., deprecating unused fields, updating test fixtures to 1.0.0).

### Claude's Discretion
- How to discover and collect real open-source GSD/SpecKit projects for stranger specs
- Exact batch execution automation (script vs manual CLI invocations)
- Field audit specifics (which fields to review, promotion/deprecation decisions)
- CHANGELOG.md format and detail level
- Whether to update existing test fixtures from 0.x to 1.0.0 or leave them as-is

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Gate 3 Requirements
- `.planning/REQUIREMENTS.md` -- GATE-01 through GATE-04 (gate-specific requirements)
- `.planning/ROADMAP.md` -- Phase 7 success criteria (4 criteria)

### Warning codes (baseline for "new pattern" detection)
- `src/ironspec/parsers/gsd.py` -- GSD parser warning codes (gsd.governance_keywords_detected, etc.)
- `src/ironspec/parsers/speckit.py` -- SpecKit parser warning codes (speckit.status_inferred, speckit.feature_boundary_heuristic, etc.)
- `src/ironspec/parsers/_plan.py` -- Plan parser warnings (gsd.malformed_task_block, gsd.unmapped_section.*)
- `src/ironspec/parsers/_conventions.py` -- Convention parser warnings (gsd.convention_unstructured)
- `src/ironspec/parsers/_tasks.py` -- Task parser warnings (speckit.task_unmatched)
- `src/ironspec/emitters/gsd.py` -- GSD emitter warnings (gsd.inexpressible_field, gsd.acceptance_criteria_truncated)
- `src/ironspec/emitters/speckit.py` -- SpecKit emitter warnings (speckit.emit.no_spec_node)
- `src/ironspec/emitters/_plan.py` -- Plan emitter warnings (gsd.missing_extensions, gsd.non_verifiable_criterion)
- `src/ironspec/emitters/_conventions_emit.py` -- Convention emitter warnings (gsd.emit.empty_constitution)
- `src/ironspec/emitters/_constitution.py` -- Constitution emitter warnings (speckit.emit.empty_constitution)
- `src/ironspec/emitters/_technical_plan.py` -- Technical plan emitter warnings (speckit.emit.no_constraints)

### Translate command (primary execution path for Gate 3)
- `src/ironspec/cli/translate.py` -- `ironspec translate` pipeline orchestration
- `src/ironspec/cli/main.py` -- `ironspec validate` exit code pattern

### Schema & models (for version bump and field audit)
- `src/ironspec/models/base.py` -- IRNode, NodeType, StatusEnum, schema_version field
- `src/ironspec/models/warnings.py` -- ParseWarning, EmitWarning, WarningSeverity
- `src/ironspec/models/__init__.py` -- AnyIRNode discriminated union
- `docs/ir-schema.md` -- IR schema specification (source of truth for field definitions)

### Prior Gate results (reference for gate methodology)
- `phase-01/gate1-results/` -- Gate 1 batch validation reports and methodology

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `ironspec translate` CLI command: Full pipeline (detect -> parse -> validate -> vault write). Gate 3 batches can invoke this per spec.
- `ironspec translate --dry-run`: Parse + validate without vault writes. Useful for crash detection pass.
- Warning model (`ParseWarning`, `EmitWarning`): Structured with `code` field that enables pattern matching for new-category detection.
- Existing test fixtures in `tests/fixtures/`: Reference for what domains/projects are NOT stranger specs.

### Established Patterns
- Warning codes follow `{tool}.{description}` or `{tool}.{category}.{detail}` pattern (e.g., `gsd.unmapped_section.methodology`)
- Exit codes: 0 (success), 1 (error), 2 (warnings)
- Gate 1 established the batch validation methodology in Phase 1

### Integration Points
- Gate 3 script consumes `ironspec translate` output
- Loss surface doc aggregates warning codes from all batch runs
- Schema version bump touches `src/ironspec/models/base.py` and validator logic

</code_context>

<specifics>
## Specific Ideas

No specific requirements -- open to standard approaches.

</specifics>

<deferred>
## Deferred Ideas

None -- discussion stayed within phase scope.

</deferred>

---

*Phase: 07-gate-3-validation*
*Context gathered: 2026-04-19*
