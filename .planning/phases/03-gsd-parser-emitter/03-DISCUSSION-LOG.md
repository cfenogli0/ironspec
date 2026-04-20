# Phase 3: GSD Parser & Emitter - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md — this log preserves the alternatives considered.

**Date:** 2026-04-01
**Phase:** 03-gsd-parser-emitter
**Areas discussed:** Hierarchy mapping rules, Round-trip scope, Raw import granularity, Gate 2 test specs, Cross-tool provenance (EMIT-06), Parser entry point API, Supersedes chain (PARS-09), Emitter output structure, Error handling strategy, Auto-detection (PARS-06)

---

## Hierarchy Mapping Rules

### Plan-to-node mapping

| Option | Description | Selected |
|--------|-------------|----------|
| PlanNode + TaskNodes | Each PLAN.md → PlanNode, each `<task>` block → TaskNode. Full granularity. | ✓ |
| PlanNode only | Task details stay as structured data inside PlanNode. Simpler but loses task identity. | |
| You decide | Claude's discretion. | |

**User's choice:** PlanNode + TaskNodes
**Notes:** Preserves task-level granularity flagged as lost in Phase 1.

### Auxiliary file mapping

| Option | Description | Selected |
|--------|-------------|----------|
| Full mapping — all become nodes | CONTEXT.md → ContextNode, RESEARCH.md → ResearchNode, DISCUSSION-LOG.md → ContextNode. | ✓ |
| CONTEXT + RESEARCH only | Skip DISCUSSION-LOG.md and execution artifacts. | |
| You decide | | |

**User's choice:** Full mapping — all become nodes

### Execution artifacts

| Option | Description | Selected |
|--------|-------------|----------|
| Skip execution artifacts | SUMMARY.md, VERIFICATION.md etc are execution records, not spec content. | |
| Include as ContextNodes | Parse them as ContextNodes with subtype marker. | ✓ |
| You decide | | |

**User's choice:** Include as ContextNodes

### Project-level node

| Option | Description | Selected |
|--------|-------------|----------|
| PhaseNodes only | No project-level representation. | |
| ProjectNode + PhaseNodes | Top-level node for ROADMAP overview. | ✓ |
| You decide | | |

**User's choice:** ProjectNode + PhaseNodes

### Node type for project level

| Option | Description | Selected |
|--------|-------------|----------|
| Reuse SpecNode | SpecNode has the right fields. No new type. | ✓ |
| New ProjectNode type | Distinct type with project-specific fields. | |
| You decide | | |

**User's choice:** Reuse SpecNode

### DISCUSSION-LOG.md parsing

| Option | Description | Selected |
|--------|-------------|----------|
| Opaque body content | Store full markdown body, don't parse Q&A structure. | ✓ |
| Structured extraction | Parse Q&A tables into structured data. | |
| You decide | | |

**User's choice:** Opaque body content

### Task parsing method

| Option | Description | Selected |
|--------|-------------|----------|
| Parse XML structure | Extract `<task>` blocks via XML/regex. Precise field mapping. | ✓ |
| Markdown section parsing | Treat tasks as numbered sections. | |
| You decide | | |

**User's choice:** Parse XML structure

### Wave metadata handling

| Option | Description | Selected |
|--------|-------------|----------|
| Extensions | Store in extensions.gsd. Preserved for round-trip. | ✓ |
| Drop with warning | Emit parse_warnings for lost metadata. | |
| You decide | | |

**User's choice:** Extensions

---

## Round-trip Scope

### Field coverage

| Option | Description | Selected |
|--------|-------------|----------|
| Core fields only | Lossless for goal, acceptance_criteria, constraints. Others best-effort. | |
| All parsed fields | Every extracted field must survive round-trip. | |
| All parsed + directory structure | Fields AND file layout must survive. | ✓ |

**User's choice:** All parsed + directory structure

### Directory naming fidelity

| Option | Description | Selected |
|--------|-------------|----------|
| Exact naming reproduction | Same directory names and file naming patterns. | |
| Semantic equivalence | Correct structure and content, naming may differ slightly. | ✓ |
| You decide | | |

**User's choice:** Semantic equivalence

### Diff method

| Option | Description | Selected |
|--------|-------------|----------|
| Structured field diff | Re-parse emitted output, compare IR trees field-by-field. | ✓ |
| File-level text diff | Diff original vs emitted files line by line. | |
| Both | Structured as automated, file-level as supplementary. | |

**User's choice:** Structured field diff

### Round-trip test harness

| Option | Description | Selected |
|--------|-------------|----------|
| Reusable utility in package | `ironspec.testing.round_trip` — Phase 4 reuses. | ✓ |
| Phase 3 test script | Tests specific to GSD. Phase 4 builds its own. | |
| You decide | | |

**User's choice:** Reusable utility in package

---

## Raw Import Granularity

### Granularity

| Option | Description | Selected |
|--------|-------------|----------|
| One per source file | Each file gets own raw import + checksum. | ✓ |
| One per phase directory | Bundle all files in a phase. | |
| One per parse invocation | Single raw import for entire project. | |
| You decide | | |

**User's choice:** One per source file

### Content storage

Full verbatim content (recommended by Claude — storage cost negligible for markdown files).

---

## Gate 2 Test Specs

**User's choice:** Mix of this project's .planning/ + acme-platform .planning/ + open-source GSD repos

---

## Cross-tool Provenance (EMIT-06)

| Option | Description | Selected |
|--------|-------------|----------|
| Provenance footer only | Basic attribution footer. Cross-tool lineage deferred to vault. | ✓ |
| Machine-readable provenance | Structured metadata block for re-import detection. | |
| Defer to Phase 5+ | Skip EMIT-06 entirely in Phase 3. | |

**User's choice:** Provenance footer only
**Notes:** Claude recommended this approach. Rationale: Phase 3 scope is GSD-to-GSD round-trip. Machine-readable provenance is premature without knowing Phase 4's SpecKit format. Vault layer (Phase 5) has full DAG and is the right place to solve cross-tool lineage.

---

## Parser Entry Point API

| Option | Description | Selected |
|--------|-------------|----------|
| Project-level entry point | Single parse_gsd(root) → all nodes. | |
| Two-level API | parse_gsd_project(root) + parse_gsd_phase(phase_dir). | ✓ |
| You decide | | |

**User's choice:** Two-level API

---

## Supersedes Chain (PARS-09)

### Trigger condition

| Option | Description | Selected |
|--------|-------------|----------|
| Checksum diff only | New nodes only when source changed. Idempotent re-parse. | ✓ |
| Always on re-parse | Every invocation creates new nodes. | |
| You decide | | |

**User's choice:** Checksum diff only

### Prior raw import lookup

| Option | Description | Selected |
|--------|-------------|----------|
| Output directory scan | Scan for existing raw imports. | |
| Registry/index file | JSON/YAML index mapping paths to raw import IDs + checksums. | ✓ |
| You decide | | |

**User's choice:** Registry/index file

---

## Emitter Output Structure

### ROADMAP generation

| Option | Description | Selected |
|--------|-------------|----------|
| Full ROADMAP reconstruction | Complete ROADMAP.md from SpecNode + PhaseNodes. | ✓ |
| Structural skeleton | Phase entries only, overview/milestones best-effort. | |
| You decide | | |

**User's choice:** Full ROADMAP reconstruction

### PLAN.md format

| Option | Description | Selected |
|--------|-------------|----------|
| Rich format from extensions | Full GSD format: frontmatter, XML task blocks, verification sections. | ✓ |
| Template format | Simplified emitter spec template. | |
| You decide | | |

**User's choice:** Rich format from extensions

---

## Error Handling Strategy

| Option | Description | Selected |
|--------|-------------|----------|
| Skip file with warning | Log warning, skip bad file, continue. | |
| Fail the whole parse | Exception on first malformed file. | |
| Partial extraction | Extract what's parseable, create node with warnings. | ✓ |

**User's choice:** Partial extraction

---

## Auto-detection (PARS-06)

| Option | Description | Selected |
|--------|-------------|----------|
| High only — all three required | ROADMAP.md + phases/ + PLAN.md all present. Conservative. | ✓ |
| Medium+ with scoring | Weighted scoring for partial indicators. | |
| You decide | | |

**User's choice:** High only — all three required

---

## Claude's Discretion

- Internal package layout for parsers/emitters
- Registry/index file format and location
- Round-trip test utility API details
- GSD markdown formatting variation handling
- Whether to update design docs

## Deferred Ideas

- W3C PROV-DM provenance model — Phase 5+
- Machine-readable cross-tool provenance — vault layer
- Markdown AST parsing investment — v2
- CLI translate/emit subcommand wiring — stubs only in Phase 3
