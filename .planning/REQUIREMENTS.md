# Requirements: IronSpec

**Defined:** 2026-03-26
**Core Value:** Same-tool round-trip fidelity with zero silent loss

## v1 Requirements

Requirements for initial release. Each maps to roadmap phases.

### Schema

- [x] **SCHM-01**: IR schema defines typed fields with required/optional/recommended status
- [x] **SCHM-02**: Pydantic model enforces field types, enums, and required fields via strict mode
- [x] **SCHM-03**: Cross-field validation enforces rules (blocked_by required when status=blocked, derived_from required on parsed docs)
- [x] **SCHM-04**: Schema version field present on all documents; validator rejects incompatible versions
- [x] **SCHM-05**: Constitution modeled as separate node type (`type: spec | constitution`) with `governed_by` relationship edge
- [x] **SCHM-06**: Extension fields require written justification; fields in >30% of specs flagged for promotion decision

### Validation

- [x] **VALD-01**: `ironspec validate <file>` returns exit 0 (pass), 1 (error), 2 (warn)
- [x] **VALD-02**: Validation script reports field coverage (mapped, warned, unmapped, extensions) against real specs
- [x] **VALD-03**: Validation script detects extension fields crossing >30% appearance threshold
- [x] **VALD-04**: Validation script compares constitution-as-node fidelity vs constraint flattening
- [x] **VALD-05**: Gate 1 manual translation completed on 10 real specs with zero new field categories in final 3

### Parsing

- [x] **PARS-01**: GSD parser extracts one IR node per phase from ROADMAP.md + phase directories
- [x] **PARS-02**: SpecKit parser extracts one IR node per feature from .specify/ structure
- [x] **PARS-03**: Parsers detect feature boundaries automatically (heading structure, directory layout)
- [x] **PARS-04**: Raw import node created before IR node on every parse, with SHA-256 checksum
- [x] **PARS-05**: Every unmapped source field produces an explicit parse_warning (no silent drops)
- [x] **PARS-06**: Auto-detection identifies source tool by directory structure with confidence score
- [x] **PARS-07**: Drift detection compares source file checksum against raw import node checksum
- [x] **PARS-08**: Constitution node created from SpecKit constitution.md; GSD does not fabricate constitutions
- [x] **PARS-09**: Re-parse of modified source creates new raw import + new IR node with `supersedes` link

### Emission

- [x] **EMIT-01**: GSD emitter produces valid PLAN.md structure from IR node
- [x] **EMIT-02**: SpecKit emitter produces valid .specify/ structure from IR node
- [x] **EMIT-03**: Emitters generate emit_warnings for fields that can't be expressed in target format
- [x] **EMIT-04**: Emitted files carry IronSpec provenance attribution footer
- [x] **EMIT-05**: Emitters are read-only against IR documents (never modify source IR)
- [x] **EMIT-06**: Cross-tool provenance marker written to emitted output (best-effort, for re-import lineage)

### Round-Trip Fidelity

- [x] **TRIP-01**: GSD -> IR -> GSD round-trip is lossless (goal, acceptance_criteria, constraints identical)
- [x] **TRIP-02**: SpecKit -> IR -> SpecKit round-trip is lossless
- [x] **TRIP-03**: 5 real GSD specs pass Gate 2 round-trip diff checklist
- [x] **TRIP-04**: 5 real SpecKit specs pass Gate 2 round-trip diff checklist
- [x] **TRIP-05**: Every diff between IR v1 and IR v2 is explained by a parse_warning or emit_warning

### Vault Integration

- [ ] **VALT-01**: Raw import nodes filed to `$VAULT_PATH/specs/imports/raw/`
- [ ] **VALT-02**: IR spec nodes filed to `$VAULT_PATH/specs/`
- [ ] **VALT-03**: Constitution nodes filed to `$VAULT_PATH/specs/constitutions/`
- [ ] **VALT-04**: Wikilinks created for all relationship edges (depends_on, derived_from, governed_by, supersedes, related)
- [ ] **VALT-05**: Stubs generated for missing dependency targets
- [ ] **VALT-06**: Vault boundary enforcement via `assert_vault_access` — no writes outside `$VAULT_PATH/specs/`
- [ ] **VALT-07**: 25+ Dataview queries return correct results against a populated test vault
- [ ] **VALT-08**: Warning report node filed to vault when warnings exist

### Skill

- [x] **SKLL-01**: `spec-translate` Claude Code skill installed and runnable via `/spec-translate <path>`
- [x] **SKLL-02**: Skill runs end-to-end from foreign spec file to vault node without manual intervention
- [x] **SKLL-03**: `--dry-run` mode parses and validates without vault writes
- [x] **SKLL-04**: Session report filed to vault on every run
- [x] **SKLL-05**: Error handling: crash report filed to vault, no partial state left

### Infrastructure

- [x] **INFR-01**: Python package installable via `pip install -e .`
- [x] **INFR-02**: CLI entry point `ironspec` with subcommands: validate, translate, emit
- [x] **INFR-03**: No LLM calls in core package — pure Python only
- [x] **INFR-04**: Frontmatter read/write round-trip preserves all fields exactly

### Gate 3 Validation

- [ ] **GATE-01**: 10 stranger specs parsed with zero crashes
- [ ] **GATE-02**: Two consecutive clean batches (20 total) with no new warning categories
- [ ] **GATE-03**: Known loss surface documented and reviewed
- [ ] **GATE-04**: Schema version bumped to 1.0.0

## v2 Requirements

Deferred to future release. Tracked but not in current roadmap.

### Additional Parsers

- **BMAD-01**: BMAD parser and emitter
- **OPEN-01**: OpenSpec parser and emitter

### Tooling

- **TOOL-01**: Schema migration tooling for version upgrades
- **TOOL-02**: Vault integrity check command (`ironspec vault check`)
- **TOOL-03**: Standalone CLI use outside LLM context (no skill layer dependency)

### Advanced Provenance

- **PROV-01**: W3C PROV-DM compliant provenance model for cross-tool lineage
- **PROV-02**: Vault provenance visualization (graph view integration)

## Out of Scope

| Feature | Reason |
|---------|--------|
| BMAD, OpenSpec parsers | Adapters added after v1 stabilizes the IR |
| GUI or web interface | CLI-first; Obsidian is the browsing UI |
| Real-time file watching | Batch process, not a daemon |
| Automatic spec generation from code | Different problem domain |
| Execution layer | IronSpec describes specs, does not run them |
| Schema migration tooling | Re-import from raw nodes; premature for v1 |
| Conflict resolution | Surface conflicts, don't auto-resolve |
| LLM calls in core | Pure Python core; LLM in skill layer only |

## Traceability

| Requirement | Phase | Status |
|-------------|-------|--------|
| SCHM-01 | Phase 1 | Complete (01-01) |
| SCHM-02 | Phase 2 | Complete (02-01) |
| SCHM-03 | Phase 2 | Complete (02-01) |
| SCHM-04 | Phase 2 | Complete (02-01) |
| SCHM-05 | Phase 1 | Complete (01-01) |
| SCHM-06 | Phase 1 | Complete (01-02) |
| VALD-01 | Phase 2 | Complete |
| VALD-02 | Phase 1 | Complete (01-02) |
| VALD-03 | Phase 1 | Complete (01-02) |
| VALD-04 | Phase 1 | Complete (01-02) |
| VALD-05 | Phase 1 | Complete (01-03) |
| PARS-01 | Phase 3 | Complete |
| PARS-02 | Phase 4 | Complete |
| PARS-03 | Phase 3 | Complete |
| PARS-04 | Phase 3 | Complete |
| PARS-05 | Phase 3 | Complete |
| PARS-06 | Phase 3 | Complete |
| PARS-07 | Phase 3 | Complete |
| PARS-08 | Phase 3 | Complete |
| PARS-09 | Phase 3 | Complete |
| EMIT-01 | Phase 3 | Complete |
| EMIT-02 | Phase 4 | Complete |
| EMIT-03 | Phase 3 | Complete |
| EMIT-04 | Phase 3 | Complete |
| EMIT-05 | Phase 3 | Complete |
| EMIT-06 | Phase 3 | Complete |
| TRIP-01 | Phase 3 | Complete |
| TRIP-02 | Phase 4 | Complete |
| TRIP-03 | Phase 3 | Complete |
| TRIP-04 | Phase 4 | Complete |
| TRIP-05 | Phase 3 | Complete |
| VALT-01 | Phase 5 | Pending |
| VALT-02 | Phase 5 | Pending |
| VALT-03 | Phase 5 | Pending |
| VALT-04 | Phase 5 | Pending |
| VALT-05 | Phase 5 | Pending |
| VALT-06 | Phase 5 | Pending |
| VALT-07 | Phase 5 | Pending |
| VALT-08 | Phase 5 | Pending |
| SKLL-01 | Phase 6 | Complete (06-02) |
| SKLL-02 | Phase 6 | Complete (06-01) |
| SKLL-03 | Phase 6 | Complete (06-01) |
| SKLL-04 | Phase 6 | Complete (06-01) |
| SKLL-05 | Phase 6 | Complete (06-01) |
| INFR-01 | Phase 2 | Complete (02-01) |
| INFR-02 | Phase 2 | Complete |
| INFR-03 | Phase 2 | Complete (02-01) |
| INFR-04 | Phase 2 | Complete |
| GATE-01 | Phase 7 | Pending |
| GATE-02 | Phase 7 | Pending |
| GATE-03 | Phase 7 | Pending |
| GATE-04 | Phase 7 | Pending |

**Coverage:**
- v1 requirements: 52 total
- Mapped to phases: 52
- Unmapped: 0

---
*Requirements defined: 2026-03-26*
*Last updated: 2026-03-26 after roadmap creation*
