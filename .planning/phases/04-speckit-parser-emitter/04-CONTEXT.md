# Phase 4: SpecKit Parser & Emitter - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the SpecKit parser and emitter for the `ironspec` package. The parser walks a `.specify/` directory and produces an IR node tree (SpecNode -> PhaseNodes per feature + ConstitutionNode from constitution.md + TaskNodes from tasks.md). The emitter takes a node tree and reconstructs a `.specify/` directory with specification.md, constitution.md, technical-plan.md, and tasks.md. Gate 2: round-trip 5 real/synthetic SpecKit specs with zero unexplained diffs. Reuses the Phase 3 round-trip test harness. Independent of Phase 3 (can parallelize) but builds on Phase 2 infrastructure.

</domain>

<decisions>
## Implementation Decisions

### Constitution mapping
- **D-01:** constitution.md becomes a ConstitutionNode (not flattened to constraints[]). Each feature's PhaseNode gets a `governed_by` edge pointing at the ConstitutionNode. This uses the IR model as designed in Phase 2 (D-09).
- **D-02:** `constraints[]` on feature PhaseNodes comes from technical-plan.md only, not constitution.md. Constitution principles live in the ConstitutionNode.
- **D-03:** The existing parser spec (`docs/parser-speckit.md`) "Constitution Handling" section is OUTDATED on this point. Downstream agents should follow D-01/D-02, not the spec's flatten-to-constraints approach. The spec's warning taxonomy entry `speckit.constitution_flattened` is no longer applicable; replace with appropriate ConstitutionNode warnings.

### Node hierarchy
- **D-04:** Each feature section in specification.md becomes a PhaseNode (reusing existing type, same as GSD phases). PhaseNode.children references TaskNodes. This keeps the type system stable and makes cross-tool vault queries uniform ("show all PhaseNodes" returns both GSD phases and SpecKit features).
- **D-05:** A single SpecNode represents the overall `.specify/` project. SpecNode.children references PhaseNodes (features) and the ConstitutionNode. source_tool=speckit.
- **D-06:** Tasks from tasks.md become TaskNodes as children of their correlated PhaseNode (or SpecNode for orphans -- see D-09).

### Gate 2 test specs
- **D-07:** Mix of real + synthetic: find 1-2 real SpecKit projects (open-source or user's own) and supplement with 3-4 synthetic fixtures. Total: 5 specs for Gate 2.
- **D-08:** Synthetic fixtures should cover edge cases: missing optional files, multi-feature specs, numbered vs unnumbered principles, different task formats, varying completion states.

### Task correlation
- **D-09:** Strict match + orphan pool. Tasks with explicit feature references ("Feature 1:", "F1:", numbered prefixes) attach to that PhaseNode. Unmatched tasks become children of the SpecNode with a parse_warning. No fuzzy/keyword matching.
- **D-10:** Parse_warning code for orphan tasks: `speckit.task_unmatched` (severity: info). Documents which tasks couldn't be attributed to a feature.

### Carried forward from Phase 3
- **D-11:** Two-level API: `parse_speckit_project(root: Path) -> list[AnyIRNode]` for full project, plus a single-feature parse function. Mirrors GSD API pattern (Phase 3 D-15).
- **D-12:** Round-trip test harness from `ironspec.testing.round_trip` reused directly (Phase 3 D-10). No duplication.
- **D-13:** Provenance footer only (EMIT-04 attribution). Footer includes source_tool, IR node ID, schema_version. Machine-readable cross-tool lineage deferred to Phase 5 (Phase 3 D-14).
- **D-14:** Semantic equivalence for round-trip diffs, not byte-exact file reproduction (Phase 3 D-08).
- **D-15:** Partial extraction on malformed files. Extract what's parseable, attach parse_warnings for missing fields. No fail-fast (Phase 3 D-20).

### Raw import handling
- **D-16:** One raw import node per `.specify/` project (not per file), following the existing parser spec. Raw import references all source files with individual checksums per file. Drift detection checks each checksum independently.

### Claude's Discretion
- Internal module layout for SpecKit parser/emitter (e.g., `src/ironspec/parsers/speckit.py`)
- Feature boundary detection regex/parsing approach within specification.md
- How to extract technical-plan.md constraints (keyword heuristic details)
- Status inference thresholds from tasks.md completion ratios
- Whether to update `docs/parser-speckit.md` to reflect ConstitutionNode decisions

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Parser Spec
- `docs/parser-speckit.md` -- SpecKit field mapping tables, detection heuristics, raw import format, warning taxonomy (9 types), test cases. **NOTE:** Constitution Handling section is outdated per D-01/D-02/D-03; follow CONTEXT.md decisions instead.

### Emitter Spec
- `docs/emitters.md` -- SpecKit emitter field mapping (IR -> SpecKit), constitution generation from constraints, emitter warnings (5 types), round-trip loss surface tables

### IR Schema
- `docs/ir-schema.md` -- Field definitions, types, required/optional, loss surface

### Validation Protocol
- `docs/validation-protocol.md` -- Gate 2 process and pass criteria (target for this phase)

### Phase 2 Models (source of truth for node types)
- `src/ironspec/models/base.py` -- IRNode base, NodeType enum, StatusEnum, SourceToolEnum
- `src/ironspec/models/spec.py` -- SpecNode (project-level representation)
- `src/ironspec/models/phase.py` -- PhaseNode (used for SpecKit features per D-04)
- `src/ironspec/models/task.py` -- TaskNode
- `src/ironspec/models/context.py` -- ContextNode
- `src/ironspec/models/warnings.py` -- ParseWarning, EmitWarning, Extensions
- `src/ironspec/models/__init__.py` -- AnyIRNode discriminated union

### Phase 3 Reference Implementation
- `src/ironspec/parsers/gsd.py` -- GSD parser (structural reference for SpecKit parser)
- `src/ironspec/emitters/gsd.py` -- GSD emitter (structural reference for SpecKit emitter)
- `src/ironspec/parsers/_registry.py` -- Registry, create_raw_import, file_checksum (reusable)
- `src/ironspec/testing/round_trip.py` -- Parser-agnostic round-trip harness (reuse directly)

### Phase 3 Context (prior decisions)
- `.planning/phases/03-gsd-parser-emitter/03-CONTEXT.md` -- GSD parser decisions, many carried forward

### Existing Test Specs
- `test-specs/` -- 12 translated IR documents from Phase 1 (reference for expected field patterns)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/ironspec/models/` -- All 7 node types with Pydantic validators. SpecKit parser output is these same model instances.
- `src/ironspec/io/frontmatter.py` -- `read_frontmatter()` / `write_frontmatter()` for reading constitution.md and other files with potential frontmatter.
- `src/ironspec/parsers/_registry.py` -- Registry class, `create_raw_import()`, `file_checksum()`. Reusable for SpecKit raw imports.
- `src/ironspec/testing/round_trip.py` -- `run_round_trip()` takes (parse_fn, emit_fn, source_dir), returns RoundTripReport with field diffs. Designed for Phase 4 reuse.
- `src/ironspec/validate/schema.py` -- `validate_document()` for validating emitted files.

### Established Patterns
- GSD parser uses internal modules: `_roadmap.py`, `_plan.py`, `_registry.py` + main `gsd.py` entry point
- GSD emitter uses internal modules: `_roadmap.py`, `_plan.py` + main `gsd.py` entry point
- Pydantic discriminated union on `type` field for node deserialization
- Extensions model: `extensions.tool` + `extensions.data` for tool-specific metadata
- ParseWarning/EmitWarning are structured sub-models with code, field, severity, message

### Integration Points
- Parser output -> `AnyIRNode` instances (consumed by validate_document, emitter, vault layer)
- Emitter input -> `AnyIRNode` instances
- CLI `ironspec translate` / `ironspec emit` stubs exist from Phase 2 (will wire in later phases)
- Round-trip harness takes parse_fn and emit_fn callables

</code_context>

<specifics>
## Specific Ideas

- SpecKit's `.specify/` is the one source tool with a dedicated constitution file. This is the proving ground for ConstitutionNode + governed_by edges. The parser should create the richest ConstitutionNode possible (preserving section structure, numbered principles, and any metadata).
- Real SpecKit projects may be scarce. The researcher should check the SpecKit repo/docs for example projects and any open-source repos using the `.specify/` convention. If none found, synthetic fixtures must be structurally faithful to the SpecKit format.
- The parser spec already defines 8 test cases (TC-SK-001 through TC-SK-008). These should inform the test fixtures and Gate 2 test matrix.

</specifics>

<deferred>
## Deferred Ideas

None -- discussion stayed within phase scope.

</deferred>

---

*Phase: 04-speckit-parser-emitter*
*Context gathered: 2026-04-18*
