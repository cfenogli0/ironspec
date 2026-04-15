# Phase 2: Core Infrastructure - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md -- this log preserves the alternatives considered.

**Date:** 2026-03-27
**Phase:** 02-core-infrastructure
**Areas discussed:** Node type hierarchy, SpecKit document structure, Validation script absorption, Frontmatter round-trip semantics

---

## Node Type Hierarchy

| Option | Description | Selected |
|--------|-------------|----------|
| Base + subclasses | IRNode base with shared fields, then SpecNode/PhaseNode/PlanNode/etc subclasses. Discriminated union for deserialization. | ✓ |
| Single model with conditional validation | One IRNode model, all fields optional, type field determines which are required. | |
| Flat DAG with edges | All node types are separate documents linked by relationship edges. | |

**User's choice:** Base + subclasses
**Notes:** User confirmed hierarchical nodes are a primary deliverable, not a stub.

### Follow-up: Parent-child relationships

| Option | Description | Selected |
|--------|-------------|----------|
| Flat DAG with edges | Every node is its own document/file. Links via edges. Mirrors Obsidian vault. | ✓ |
| Nested containment | PhaseNode contains PlanNode objects. Richer structure but harder to query. | |

**User's choice:** Flat DAG with edges

---

## SpecKit Document Structure

| Option | Description | Selected |
|--------|-------------|----------|
| Reuse PlanNode | SpecKit tasks.md maps to PlanNode. Same type works for both tools. | |
| New SpecKitTaskListNode | Separate type preserving SpecKit semantics exactly. | |
| Research first | Phase 2 researcher does deep-dive before committing. | ✓ (modified) |

**User's choice:** Research first, but with bias toward reuse
**Notes:** User wanted to discuss tradeoffs before committing. The tension: reusing types keeps the model small but may lose SpecKit-specific semantics; tool-specific types preserve fidelity but fragment the model. Decision: researcher produces field-by-field comparison, biased toward reuse unless >20% field mismatch.

---

## Validation Script Absorption

| Option | Description | Selected |
|--------|-------------|----------|
| Absorb coverage logic into package | Field classification, coverage reporting become ironspec library functions. | |
| Keep script separate | ironspec validate does Pydantic validation; standalone script does coverage. | |
| You decide | Claude's discretion. The important thing is VALD-01 works. | ✓ |

**User's choice:** Claude's discretion

---

## Frontmatter Round-Trip Semantics

| Option | Description | Selected |
|--------|-------------|----------|
| Semantic equivalence | Same data when re-parsed. Key order, quoting may differ. | |
| Byte-identical | Exact same bytes. Requires round-trip-aware YAML library. | |
| Semantic + key order preserved | Data identical AND keys in original order. Quoting may differ. | ✓ |

**User's choice:** Semantic + key order preserved
**Notes:** This likely requires ruamel.yaml or equivalent. Researcher should evaluate library options.

---

## Claude's Discretion

- Package internal layout (src/ironspec/ structure)
- CLI framework choice (click, typer, argparse)
- Validation script absorption strategy
- CLI subcommand stubs for translate/emit
- YAML library selection
- Schema version compatibility strategy

## Deferred Ideas

- W3C PROV-DM provenance model -- Phase 3 researcher
- Markdown AST parsing vs regex -- Phase 3/4
- Schema migration tooling -- v2
- Vault integrity check -- v2
