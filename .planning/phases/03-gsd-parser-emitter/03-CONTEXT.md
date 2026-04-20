# Phase 3: GSD Parser & Emitter - Context

**Gathered:** 2026-04-01
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the GSD parser and emitter for the `ironspec` package. The parser walks a GSD `.planning/` directory and produces a full hierarchical IR node tree (SpecNode → PhaseNodes → PlanNodes → TaskNodes + ContextNodes + ResearchNodes). The emitter takes a node tree and reconstructs a `.planning/` directory with full ROADMAP.md and rich PLAN.md files. Gate 2: round-trip 5 real GSD specs with zero unexplained diffs. Includes raw import creation, auto-detection, drift detection, supersedes chain, and a reusable round-trip test harness.

</domain>

<decisions>
## Implementation Decisions

### Hierarchy mapping rules
- **D-01:** ROADMAP.md overview/milestones → SpecNode (reuse existing type, not a new ProjectNode). SpecNode.children references PhaseNodes. source_tool=gsd.
- **D-02:** Each phase entry in ROADMAP.md + its phase directory → PhaseNode. PhaseNode.children references PlanNodes, ContextNodes, ResearchNodes, and other child nodes from that directory.
- **D-03:** Each PLAN.md → PlanNode. Each `<task>` XML block inside PLAN.md → TaskNode. Parse XML structure directly (not markdown sections). PlanNode.children references TaskNodes.
- **D-04:** CONTEXT.md → ContextNode, RESEARCH.md → ResearchNode, DISCUSSION-LOG.md → ContextNode with opaque body content (don't parse internal Q&A structure).
- **D-05:** Execution artifacts (SUMMARY.md, VERIFICATION.md, VALIDATION.md, UAT.md) → ContextNodes. These are included in the parse, not skipped.
- **D-06:** Wave metadata (wave number, depends_on, autonomous flag) from PLAN.md frontmatter → extensions.gsd on PlanNode. Preserved for round-trip.

### Round-trip scope
- **D-07:** Round-trip fidelity covers ALL parsed fields AND directory structure — not just goal, acceptance_criteria, and constraints. Every field the parser extracts must survive the round-trip.
- **D-08:** Directory structure: semantic equivalence. Correct structure and content, but naming may differ slightly (e.g., slug variations). Not byte-exact filename reproduction.
- **D-09:** Round-trip diff method: structured field diff. Re-parse the emitted output, compare IR node trees field-by-field. Every field difference must be explained by a parse_warning or emit_warning.
- **D-10:** Round-trip test harness: reusable utility in the ironspec package (e.g., `ironspec.testing.round_trip`). Parser-agnostic — takes (parse_fn, emit_fn, source_dir) and returns diff report. Phase 4 reuses it for SpecKit.

### Raw import granularity
- **D-11:** One raw import node per source file (ROADMAP.md, each PLAN.md, each CONTEXT.md, etc.). Each has its own SHA-256 checksum. Drift detection is per-file.
- **D-12:** Raw import nodes store full verbatim content in the body. Complete provenance — original is reconstructable from the raw import alone.

### Gate 2 test specs
- **D-13:** 5 real GSD specs from a mix of sources: this project's `.planning/`, acme-platform `.planning/`, and open-source GSD repos. Goal is structural variety (different phase counts, completion states, auxiliary file presence).

### Cross-tool provenance (EMIT-06)
- **D-14:** Provenance footer only (EMIT-04 attribution). Footer includes source_tool, IR node ID, schema_version. Satisfies EMIT-06 at best-effort level. Machine-readable cross-tool lineage deferred to vault layer (Phase 5).

### Parser entry point API
- **D-15:** Two-level API: `parse_gsd_project(root: Path) -> list[AnyIRNode]` for full project parse, and `parse_gsd_phase(phase_dir: Path) -> list[AnyIRNode]` for single-phase incremental parse. Phase 4 mirrors this pattern. Phase 6 (skill) calls the project-level entry point.

### Supersedes chain (PARS-09)
- **D-16:** Supersedes triggers on checksum diff only. Compare source file checksum against existing raw import. If different → new raw import + new IR nodes with supersedes links. If same → skip (idempotent re-parse).
- **D-17:** Prior raw import lookup via registry/index file (JSON or YAML). Maps source paths to latest raw import node IDs and checksums. Faster than directory scanning.

### Emitter output structure
- **D-18:** Full ROADMAP.md reconstruction from SpecNode + PhaseNodes: overview from SpecNode.context, milestones section, phase entries with goals/deps/success criteria/plans, progress table.
- **D-19:** Rich PLAN.md format from PlanNode + TaskNodes + extensions.gsd: reconstruct frontmatter (wave, depends_on, autonomous), XML `<task>` blocks, and verification sections. Not the simplified emitter spec template.

### Error handling
- **D-20:** Partial extraction on malformed files. Extract whatever fields are parseable, create a node with partial data, attach parse_warnings explaining what's missing. No fail-fast on bad files — return maximum information.

### Auto-detection (PARS-06)
- **D-21:** High confidence only for auto-detection. All three indicators required: .planning/ROADMAP.md exists + .planning/phases/ directory exists + at least one PLAN.md under phases/. Partial indicators return low confidence without auto-parsing.

### Claude's Discretion
- Internal package layout for parsers/emitters (e.g., `src/ironspec/parsers/gsd.py`, `src/ironspec/emitters/gsd.py`)
- Registry/index file format and location
- Round-trip test utility API details
- How to handle GSD-specific markdown formatting variations across projects
- Whether to update `docs/parser-gsd.md` and `docs/emitters.md` to reflect hierarchical parsing decisions

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Parser Spec
- `docs/parser-gsd.md` — GSD field mapping tables (phase-level and slice-level), detection heuristics, raw import node format, warning taxonomy (8 types), test cases

### Emitter Spec
- `docs/emitters.md` — Emitter contract (signature, EmitResult), GSD emitter field mapping (IR → GSD), GSD PLAN.md template, GSD emitter warnings (4 types)

### IR Schema
- `docs/ir-schema.md` — Current schema: field definitions, types, required/optional, loss surface tables

### Validation Protocol
- `docs/validation-protocol.md` — Gate 1/2/3 process, pass criteria (Gate 2 is the target for this phase)

### Phase 1 Artifacts
- `test-specs/` — 12 translated IR documents (reference for expected field patterns)
- `test-specs/reports/gate1-log.md` — Known Loss Surface section, GSD granularity analysis, hierarchical node decision
- `scripts/validate_coverage.py` — 645-line standalone validation script (coverage analysis functions that may inform parser testing)

### Phase 2 Models (source of truth for node types)
- `src/ironspec/models/base.py` — IRNode base class, NodeType enum, StatusEnum, SourceToolEnum
- `src/ironspec/models/phase.py` — PhaseNode (goal, context, children, acceptance_criteria, constraints)
- `src/ironspec/models/plan.py` — PlanNode (goal, context, children, constraints)
- `src/ironspec/models/task.py` — TaskNode fields
- `src/ironspec/models/context.py` — ContextNode fields
- `src/ironspec/models/research.py` — ResearchNode fields
- `src/ironspec/models/spec.py` — SpecNode fields (used for project-level ROADMAP representation)
- `src/ironspec/models/warnings.py` — ParseWarning, EmitWarning, Extensions sub-models
- `src/ironspec/models/__init__.py` — AnyIRNode discriminated union, all public exports
- `src/ironspec/io/frontmatter.py` — read_frontmatter(), write_frontmatter() with ruamel.yaml round-trip
- `src/ironspec/validate/schema.py` — validate_document(), ValidationResult

### Phase 2 Context (prior decisions)
- `.planning/phases/02-core-infrastructure/02-CONTEXT.md` — Constitution kept (D-09), flat DAG with edges (D-03), no LLM calls (D-17)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/ironspec/models/` — All 7 node types with Pydantic validators and discriminated union. Parser output is these model instances.
- `src/ironspec/io/frontmatter.py` — `read_frontmatter(path)` and `write_frontmatter(path, metadata, body)` with ruamel.yaml round-trip. Parser uses read, emitter uses write.
- `src/ironspec/validate/schema.py` — `validate_document(path)` returns ValidationResult. Can validate emitted files during round-trip testing.
- `tests/conftest.py` — Shared fixtures (sample_spec_frontmatter, sample_constitution_frontmatter, sample_parsed_spec_frontmatter). Extend for parser/emitter test fixtures.

### Established Patterns
- Pydantic models use discriminated union on `type` field for deserialization (`AnyIRNode`)
- Extensions use `Extensions` model: `extensions.tool` (source tool name) + `extensions.data` (dict of tool-specific fields)
- PhaseNode and PlanNode have `children: list[str]` for parent-child edges
- ParseWarning/EmitWarning are structured sub-models with code, field, severity, message

### Integration Points
- Parser output → `AnyIRNode` instances (consumed by validate_document, emitter, and vault layer)
- Emitter input → `AnyIRNode` instances (same types parser produces)
- CLI will eventually wire `ironspec translate` to parser and `ironspec emit` to emitter (Phase 3 keeps these as stubs)
- Round-trip test utility will be reused by Phase 4 SpecKit parser

</code_context>

<specifics>
## Specific Ideas

- The Phase 1 Gate 1 log documents 93% content loss with one-node-per-phase. The full hierarchy (PhaseNode → PlanNode → TaskNode) is the direct solution. Phase 3 round-trip testing should quantify the improvement — what % of content is now preserved vs Phase 1's 93% loss?
- This project's own `.planning/` is the most convenient and realistic test source — it has 2 completed phases with full artifact sets (CONTEXT, RESEARCH, DISCUSSION-LOG, PLAN, SUMMARY, VERIFICATION). Use it as the primary Gate 2 test spec.
- The XML `<task>` block parsing in PLAN.md is GSD-specific structure that other spec tools don't have. The parser needs robust XML-in-markdown extraction. Research should evaluate whether to use an XML parser, regex, or markdown-aware parsing.

</specifics>

<deferred>
## Deferred Ideas

- W3C PROV-DM compliant provenance model for cross-tool lineage — Phase 5+ research
- Machine-readable cross-tool provenance markers in emitted files — deferred to vault layer
- Markdown AST parsing vs regex for structural extraction — researcher evaluates for Phase 3, but a deeper investment in AST parsing is a v2 concern
- CLI `translate` and `emit` subcommand wiring — Phase 3 keeps these as stubs per user decision

</deferred>

---

*Phase: 03-gsd-parser-emitter*
*Context gathered: 2026-04-01*
