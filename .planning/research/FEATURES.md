# Features Research — IronSpec

## Table Stakes

These must work or the tool is fundamentally broken.

### Schema Validation
- **Field-level validation**: required fields present, types correct, enums valid
- **Cross-field validation**: `blocked_by` required when `status == blocked`, `derived_from` required on parsed documents
- **Schema version checking**: reject documents written against incompatible schema versions
- **Human-readable error messages**: validation errors must say what's wrong and where
- Complexity: Medium | Phase: 2

### Parsing (Source → IR)
- **Structural extraction**: regex/heading-based field extraction from markdown
- **Feature boundary detection**: identify where one feature ends and another begins
- **Raw import node creation**: preserve original verbatim before transformation
- **Warning generation**: every unmapped field produces a warning, no silent drops
- **Checksum computation**: SHA-256 of source files for drift detection
- Complexity: High | Phase: 3-4 (one per tool)

### Emission (IR → Target)
- **Template-based output**: IR fields map to target tool's markdown structure
- **Emit warning generation**: fields that can't be expressed in target format produce warnings
- **Provenance footer**: emitted files carry attribution back to IR source
- **Read-only against IR**: emitters never modify the IR document
- Complexity: Medium | Phase: 3-4

### Round-Trip Fidelity Testing
- **Same-tool lossless**: `toolA → IR → toolA` must be identical
- **Structural diff**: field-level comparison between IR v1 and IR v2 after round-trip
- **Loss documentation**: every diff explained by a warning
- Complexity: High | Phase: 3-4 (integrated into parser/emitter phases)

### Loss Tracking
- **Structured warnings**: field, severity, message, source_excerpt
- **Severity levels**: error (required field unpopulated), warn (low confidence), info (known loss)
- **Warning taxonomy per tool**: documented set of expected warnings
- **No silent drops**: the fundamental contract
- Complexity: Medium | Phase: 1-2 (schema + validation script)

## Differentiators

These elevate IronSpec from a script to a tool.

### Drift Detection
- **Checksum-based**: detect when source file changes after import
- **Per-file granularity**: SpecKit's multi-file structure means drift detection per file, not per project
- **Re-parse recommendation**: warn user to re-parse when drift detected
- Complexity: Low | Phase: 3-4
- Depends on: Raw import nodes

### Provenance Chain
- **Immutable raw imports**: original source preserved forever
- **Supersedes chain**: re-parse creates new node linked to old via `supersedes`
- **derived_from lineage**: every IR node traces back to its raw import
- **Cross-tool provenance marker**: emitted files carry origin IR node ID (best-effort)
- Complexity: Medium | Phase: 2 (core model) + 5 (vault wiring)
- **OPEN QUESTION**: How to handle `Tool A → IR → Tool B → edit → re-import` lineage. Research existing graph provenance systems (W3C PROV, PROV-DM) for patterns.

### Constitution as Separate Node Type
- **Type field on IR**: `type: spec | constitution`
- **governed_by relationship**: spec nodes link to their governing constitution
- **Constitution-specific parser/emitter**: SpecKit maps naturally; GSD does not fabricate
- **Project-scoped fan-out**: one constitution governs many specs
- Complexity: High | Phase: 1 (schema design) + 3-4 (parser/emitter support) + 5 (vault wiring)
- **ESCAPE HATCH**: If this doesn't survive Phase 1 validation, revert to constraints-only

### Extension Field Governance
- **>30% promotion threshold**: fields appearing in >30% of translated specs must be evaluated for core promotion
- **Written justification required**: every extension field needs documented rationale
- **Periodic review**: extensions audited at each schema version bump
- Complexity: Low (process, not code) | Phase: 1 (established), ongoing

### Validation Script (Phase 1)
- **Coverage analysis**: what % of source fields map cleanly to IR
- **Loss report**: mapped, warned, unmapped, extensions breakdown
- **Threshold detection**: flag extension fields crossing >30% threshold
- **Constitution fidelity comparison**: does constitution-as-node improve round-trip over constraints flattening?
- Complexity: Medium | Phase: 1

## Anti-Features

Deliberately NOT building these.

| Feature | Why Not |
|---------|---------|
| **Automatic spec generation from code** | IronSpec describes specs, doesn't generate them. Different problem. |
| **Real-time file watching** | Batch process, not a daemon. Complexity for no value in v1. |
| **GUI / web interface** | CLI-first. Obsidian IS the UI for browsing. |
| **LLM calls in core package** | Pure Python. Deterministic. LLM assistance lives in the skill layer only. |
| **Schema migration tooling** | Re-import from raw nodes if schema changes. Migration tooling is premature. |
| **Execution layer** | IronSpec describes what to build, not how to build it. Execution is the SDD tool's job. |
| **Conflict resolution** | If two IR nodes disagree, surface it — don't auto-resolve. Human judgment required. |

## Feature Dependencies

```
Schema Validation ──► Parsing ──► Emission
       │                │            │
       │                ▼            ▼
       │          Raw Import    Provenance
       │          Nodes         Footer
       │                │
       ▼                ▼
 Validation Script  Drift Detection
       │
       ▼
 Constitution Node ──► governed_by wiring
       │
       ▼
 Vault DAG Wiring ──► Dataview Queries
       │
       ▼
 Claude Code Skill
```
