# Phase 2: Core Infrastructure - Context

**Gathered:** 2026-03-27
**Status:** Ready for planning

<domain>
## Phase Boundary

Build the `ironspec` Python package with Pydantic-enforced IR models supporting a hierarchical node type system (phase/plan/task/context/research/spec/constitution), a CLI validation command, and frontmatter I/O with round-trip field preservation. Make the constitution keep/kill verdict with real tooling. Investigate SpecKit's `.specify/` structure at the same depth GSD received in Phase 1 to ensure the node hierarchy captures both tools without major loss.

</domain>

<decisions>
## Implementation Decisions

### Node type hierarchy
- **D-01:** Base class + subclasses pattern. `IRNode` base with shared fields (id, title, version, schema_version, status, source_tool, etc.). Subclasses: `SpecNode`, `ConstitutionNode`, `PhaseNode`, `PlanNode`, `TaskNode`, `ContextNode`, `ResearchNode`. Pydantic discriminated union on `type` field for deserialization.
- **D-02:** Hierarchical node types are a PRIMARY DELIVERABLE, not a research stub. All node types must have real Pydantic validators, not just stubs. The type enum expands beyond `spec | constitution`.
- **D-03:** Flat DAG with edges. Every node is its own document/file. Parent-child relationships use edge fields (e.g., `children`, `derived_from`, `depends_on`). No nested containment. Mirrors Obsidian vault structure where each node is a separate .md file.
- **D-04:** Shared fields on the base class include: id, title, version, schema_version, type, status, source_tool, depends_on, related, extensions, parse_warnings, emit_warnings. Type-specific fields live on subclasses only.

### SpecKit document structure
- **D-05:** Phase 2 researcher must produce a field-by-field comparison of SpecKit `.specify/` artifacts (specification.md, constitution.md, tasks.md, memory/*.md) against GSD equivalents (ROADMAP entry, PLAN.md, CONTEXT.md, RESEARCH.md).
- **D-06:** Bias toward reusing existing node types (PlanNode, TaskNode, ContextNode, ResearchNode) for SpecKit artifacts unless data shows >20% field mismatch. Keeps the model small.
- **D-07:** The researcher must determine: (a) what SpecKit's `tasks.md` maps to (PlanNode or new type), (b) what `memory/*.md` maps to (ResearchNode, ContextNode, or new type), (c) whether SpecKit has structural layers beyond specification/constitution/tasks that need representation.
- **D-08:** Goal is near-lossless, algorithmic/deterministic translation for BOTH GSD and SpecKit. SpecKit must not have a worse loss surface than GSD.

### Constitution keep/kill verdict
- **D-09:** Phase 2 makes the verdict using D-16 kill criteria from Phase 1: (a) no measurable round-trip fidelity gain with real Pydantic tooling, OR (b) `governed_by` wiring creates problems the Pydantic model can't express cleanly.
- **D-10:** Run real fidelity comparison on 3+ SpecKit specs from Phase 1 test-specs. Compare: constitution-as-ConstitutionNode with `governed_by` edges vs constraints flattened into SpecNode.constraints.
- **D-11:** If killed: remove ConstitutionNode subclass, drop `governed_by` from base, update test specs. Document loss. If kept: ConstitutionNode is a full subclass with its own validators.

### Validation script absorption
- **D-12:** Claude's discretion on how Phase 1's `scripts/validate_coverage.py` (645 lines) relates to the `ironspec` package. The constraint is VALD-01 (`ironspec validate` with exit codes 0/1/2) must work. Coverage analysis, extension threshold detection, and constitution observations may be absorbed, kept separate, or split — whatever makes the most sense.

### Frontmatter round-trip
- **D-13:** "Preserves all fields exactly" means semantic equivalence with key order preserved. Read then write produces the same data when re-parsed, and keys stay in their original order. Quoting style and whitespace may differ.
- **D-14:** This likely requires `ruamel.yaml` (round-trip mode) or equivalent ordered-dict approach. Researcher should evaluate library options.

### Package structure
- **D-15:** Standard Python packaging: `pyproject.toml`, `src/ironspec/` layout, `pip install -e .` (INFR-01).
- **D-16:** CLI entry point `ironspec` with subcommands (INFR-02): `validate` is the Phase 2 deliverable. `translate` and `emit` are Phase 3/4 — stubs or omitted, Claude's discretion.
- **D-17:** No LLM calls in core package (INFR-03). All parsing/validation is deterministic.
- **D-18:** JSON Schema auto-exported from Pydantic models (Phase 1 D-02). `model.model_json_schema()`.

### Schema versioning
- **D-19:** Schema version field present on all documents (SCHM-04). Validator rejects incompatible versions. Researcher should determine the compatibility strategy (strict match, semver range, minimum version).

### Claude's Discretion
- How to structure the `src/ironspec/` internal package layout (models/, cli/, io/, etc.)
- Whether to use `click`, `typer`, or `argparse` for CLI
- How to absorb or separate the Phase 1 validation script
- CLI subcommand stubs for `translate` and `emit` (include or omit)
- Which YAML library to use for round-trip (ruamel.yaml, python-frontmatter, etc.)
- Schema version compatibility strategy details

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### IR Schema
- `docs/ir-schema.md` -- Current schema: 27 fields with type/required status, type enum, governed_by edge, loss surface tables

### Parser Specs (for understanding SpecKit structure)
- `docs/parser-gsd.md` -- GSD field mapping table, warning taxonomy (8 types), feature boundary detection
- `docs/parser-speckit.md` -- SpecKit field mapping table, constitution handling, warning taxonomy (9 types), `.specify/` directory structure

### Emitter Specs
- `docs/emitters.md` -- Emitter contract, round-trip fidelity expectations per tool combination

### Validation Protocol
- `docs/validation-protocol.md` -- Gate 1/2/3 process, pass criteria

### Phase 1 Artifacts
- `tests/test_schema_fields.py` -- SCHEMA_FIELDS dict (27 fields, programmatic reference for Pydantic model shape)
- `scripts/validate_coverage.py` -- 645-line standalone validation script (coverage analysis, extension thresholds, constitution observations)
- `test-specs/` -- 12 translated IR documents for validation testing
- `test-specs/reports/gate1-log.md` -- Known Loss Surface section: GSD granularity analysis, hierarchical node decision
- `test-specs/reports/constitution-observations.md` -- Constitution fidelity data for keep/kill verdict (4 SpecKit specs with governance data)

### Research
- `.planning/research/PITFALLS.md` -- Risk-ranked pitfalls
- `.planning/research/ARCHITECTURE.md` -- Component boundaries, build order
- `.planning/research/FEATURES.md` -- Feature categorization

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `tests/test_schema_fields.py:SCHEMA_FIELDS` -- 27-field dict that serves as the programmatic schema reference. Pydantic models should produce equivalent field definitions.
- `tests/conftest.py` -- 3 shared fixtures (sample_spec_frontmatter, sample_constitution_frontmatter, sample_parsed_spec_frontmatter). Extend for new node types.
- `scripts/validate_coverage.py` -- Coverage analysis functions (parse_ir_document, classify_fields, coverage_summary, detect_promotion_candidates, record_constitution_observations). May be absorbed into package.

### Established Patterns
- YAML frontmatter parsing via `re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)$', content, re.DOTALL)` + `yaml.safe_load`. Phase 2 replaces with proper round-trip library.
- Field classification statuses: mapped, warned, unmapped, extension (from validation script).
- Extension structure: `extensions.tool` (source tool name) + `extensions.data` (dict of tool-specific fields).

### Integration Points
- Phase 3 (GSD Parser) will `from ironspec.models import PhaseNode, PlanNode, TaskNode`
- Phase 4 (SpecKit Parser) will `from ironspec.models import SpecNode, ConstitutionNode`
- Phase 5 (Vault DAG) will use models for serialization to Obsidian vault files
- All downstream phases depend on stable Pydantic model exports

</code_context>

<specifics>
## Specific Ideas

- The Phase 1 Gate 1 log documents 93% content loss when translating GSD phases to single IR nodes. The hierarchical node types (PhaseNode containing edges to PlanNodes, which contain edges to TaskNodes) are the solution. Phase 2 must validate this by showing that a GSD phase translated to the hierarchical model retains significantly more content.
- SpecKit's `.specify/memory/` directory may contain multiple context files. The researcher should check whether these are equivalent to a single ResearchNode or need per-file nodes.
- The constitution keep/kill verdict should be made early in Phase 2 (before heavy Pydantic work), since it affects the model hierarchy.

</specifics>

<deferred>
## Deferred Ideas

- W3C PROV-DM compliant provenance model for cross-tool lineage -- Phase 3 researcher flag
- Markdown AST parsing vs regex for structural extraction -- Phase 3/4 stack decision
- Schema migration tooling for version upgrades -- v2 scope
- Vault integrity check command -- v2 scope

</deferred>

---

*Phase: 02-core-infrastructure*
*Context gathered: 2026-03-27*
