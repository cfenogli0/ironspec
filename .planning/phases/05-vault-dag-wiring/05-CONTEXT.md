# Phase 5: Vault DAG Wiring - Context

**Gathered:** 2026-04-18
**Status:** Ready for planning

<domain>
## Phase Boundary

File IR nodes into an Obsidian vault as a queryable DAG with correct relationship edges, stubs for missing targets, vault boundary enforcement, and Dataview query validation. Also includes cross-tool provenance model (deferred from Phases 3/4), bidirectional constitution/conventions mapping with full emit support, and GSD parser extension for convention file parsing.

</domain>

<decisions>
## Implementation Decisions

### Cross-tool provenance model
- **D-01:** Supersedes chain with origin_id. When a spec goes `GSD -> IR -> SpecKit -> (edit) -> re-parse`, the re-parsed IR node gets a `supersedes` link to the previous IR node AND an `origin_id` field pointing at the original source node. Vault renders this as a wikilink chain.
- **D-02:** Auto-deprecate original. When a cross-tool re-import supersedes a node, set `status=deprecated` on the original IR node. Consistent with same-tool supersedes behavior (PARS-09).
- **D-03:** Footer-based discovery. Parser reads the provenance footer (already written by emitters with source_tool, IR node ID, schema_version) during re-import and uses it to populate supersedes/origin_id automatically. No new files or flags needed.

### Constitution / conventions bidirectional mapping
- **D-04:** Constitution and conventions are the same concept across tools. Both map to ConstitutionNode. SpecKit constitution.md and GSD convention files produce the same IR node type. Parse warnings note lossy mapping where GSD conventions are less structured.
- **D-05:** Full emit support in Phase 5. When emitting a ConstitutionNode to a GSD project, produce convention-like files. When emitting to SpecKit, produce constitution.md. The vault layer handles the bidirectional mapping.
- **D-06:** GSD parser extension for convention files is Phase 5 scope (not a separate phase). Natural part of vault DAG wiring since the vault needs these nodes for the full DAG.

### GSD convention file discovery
- **D-07:** Priority chain for convention sources:
  1. **Primary:** `.planning/codebase/` files (CONVENTIONS.md, ARCHITECTURE.md, STACK.md from map-codebase). If these exist, use them.
  2. **Fallback (only if primary doesn't exist):** CLAUDE.md (project root), AGENTS.md (project root), .claude/CLAUDE.md, README.md conventions section (only if a `## Conventions` or similar heading exists).
- **D-08:** Convention files are detected but NOT parsed by default. Parser checks for their existence and only parses them when the primary `.planning/codebase/` files are absent.

### Vault path structure
- **D-09:** Per-project subdirectories under `$VAULT_PATH/specs/`. Structure: `specs/{project}/` for IR nodes, `specs/{project}/imports/raw/` for raw imports, `specs/{project}/constitutions/` for constitution nodes, `specs/{project}/reports/` for warning reports.
- **D-10:** Frontmatter arrays + inline wikilinks for all relationship edges. Edges stored in frontmatter (e.g., `depends_on: ["feat-auth-001"]`) AND rendered as `[[wikilinks]]` in body sections. Dataview reads frontmatter; humans and graph view use inline links. Matches existing templates.
- **D-11:** Minimal stubs for missing dependency targets. Stub has `id`, `title="[Stub] {id}"`, `status=stub`, `type=spec`. Body says "This node is referenced as a dependency but has not been imported yet." Enough for Dataview queries to include it.

### Vault writer API
- **D-12:** `write_to_vault(nodes: list[AnyIRNode], vault_path: Path, project: str) -> VaultWriteResult`. Returns files_written, files_skipped, stubs_created, warnings. Handles path resolution, wikilinks, stub generation, and warning reports internally.
- **D-13:** Overwrite-if-changed idempotency. Compare content hash of existing vault file vs what would be written. Skip if identical, overwrite if different. Log which files were updated. Safe for re-runs.

### Warning report nodes (VALT-08)
- **D-14:** One warning report per `write_to_vault` call. Each vault write operation that encounters any warnings creates a single warning report node aggregating all warnings across all nodes in that batch. Filed to `specs/{project}/reports/`.

### Vault boundary enforcement
- **D-15:** Strict path prefix + symlink resolution. Resolve all paths to absolute, resolve symlinks via `Path.resolve()`, then check that the resolved path starts with `$VAULT_PATH/specs/`. Raise `VaultAccessError` on violation. Prevents symlink escapes and `../` traversal.

### Test vault & Dataview validation
- **D-16:** Static fixture vault + assertion scripts. Build a test vault directory with known nodes. Write Python tests that parse vault files and verify expected frontmatter fields and wikilinks are correct for each Dataview query's expectations. No live Obsidian dependency.
- **D-17:** Real imports from this project + synthetic edges. Use ironspec's own `.planning/` and Phase 4 SpecKit fixtures as real imports. Add synthetic nodes with specific edge patterns (depends_on chains, supersedes, governed_by, cross-tool lineage) to exercise all 25+ queries.

### Claude's Discretion
- Internal package layout for vault writer (e.g., `src/ironspec/vault/`)
- Exact VaultWriteResult fields beyond the core ones listed
- How to handle vault files that exist but weren't written by ironspec
- Dataview query adjustment for per-project subdirectory structure (existing queries use `FROM "specs/"`)
- Whether to update existing Obsidian templates in `obsidian/templates/` or generate them programmatically

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Vault Integration Requirements
- `.planning/REQUIREMENTS.md` -- VALT-01 through VALT-08 (vault-specific requirements)
- `.planning/ROADMAP.md` -- Phase 5 success criteria (6 criteria including cross-tool provenance)

### IR Schema (edge types)
- `docs/ir-schema.md` -- Edge Types table (depends-on, derived-from, related, supersedes, governed-by), versioning policy

### Obsidian Templates
- `obsidian/templates/ir-spec-node.md` -- IR node vault template with frontmatter, body sections, embedded Dataview queries
- `obsidian/templates/raw-import-node.md` -- Raw import vault template with provenance anchor, drift status query
- `obsidian/templates/warning-report-and-emit-record.md` -- Warning report and emit record templates

### Dataview Query Library
- `queries/dataview-queries.md` -- 25+ Dataview queries that must return correct results against the test vault

### Phase 3 (GSD parser/emitter -- to be extended)
- `src/ironspec/parsers/gsd.py` -- GSD parser entry point (extend for convention file parsing)
- `src/ironspec/emitters/gsd.py` -- GSD emitter (extend for constitution -> conventions emit)
- `.planning/phases/03-gsd-parser-emitter/03-CONTEXT.md` -- D-14: cross-tool provenance deferred to Phase 5

### Phase 4 (SpecKit parser/emitter)
- `src/ironspec/parsers/speckit.py` -- SpecKit parser (ConstitutionNode creation reference)
- `src/ironspec/emitters/speckit.py` -- SpecKit emitter (constitution.md emit reference)
- `.planning/phases/04-speckit-parser-emitter/04-CONTEXT.md` -- D-01/D-02: constitution mapping decisions

### Phase 2 Models
- `src/ironspec/models/base.py` -- IRNode base, NodeType enum, StatusEnum
- `src/ironspec/models/warnings.py` -- ParseWarning, EmitWarning, Extensions
- `src/ironspec/models/__init__.py` -- AnyIRNode discriminated union
- `src/ironspec/io/frontmatter.py` -- read_frontmatter(), write_frontmatter()

### PROJECT.md Open Research
- `.planning/PROJECT.md` -- "Cross-tool re-import provenance" open research question (resolved by D-01/D-02/D-03)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `src/ironspec/models/` -- All 7 node types with Pydantic validators. Vault writer consumes these directly.
- `src/ironspec/io/frontmatter.py` -- `write_frontmatter()` for writing vault note files with YAML frontmatter + markdown body.
- `src/ironspec/parsers/_registry.py` -- Registry class, `create_raw_import()`, `file_checksum()`. Reuse for vault-side checksum comparison.
- `src/ironspec/emitters/gsd.py` / `speckit.py` -- Provenance footer builders (`build_provenance_footer`). Reference for footer format that the re-import parser needs to read.
- `obsidian/templates/` -- Three existing templates (ir-spec-node, raw-import-node, warning-report) define the vault note structure.
- `queries/dataview-queries.md` -- 25+ pre-written Dataview queries defining the query contracts.

### Established Patterns
- Emitters produce `EmitResult` with files dict and warnings list. Vault writer should follow similar result pattern.
- ParseWarning/EmitWarning structured sub-models with code, field, severity, message. Warning reports aggregate these.
- Registry file (`.ironspec-registry.json`) maps source paths to node IDs and checksums. Extend for vault-side tracking.

### Integration Points
- Parser output (list[AnyIRNode]) -> vault writer input (same types)
- Vault writer needs to read existing vault files to check idempotency (hash comparison)
- CLI will wire `ironspec vault write` command in this phase or Phase 6
- GSD parser extension (convention files) integrates with existing `parse_gsd_project()` entry point

</code_context>

<specifics>
## Specific Ideas

- The bidirectional constitution/conventions mapping is a key insight: SpecKit constitutions and GSD conventions (CONVENTIONS.md, CLAUDE.md, etc.) express the same concept in different formats. The ConstitutionNode in the vault is the bridge between them.
- Convention file discovery should be conservative: `.planning/codebase/` files take priority because they're structured and purpose-built. CLAUDE.md/AGENTS.md are fallback only because their content is less structured and may contain non-convention material.
- The provenance footer is already the mechanism for cross-tool discovery. No new infrastructure needed -- just smarter parsing of what emitters already write.

</specifics>

<deferred>
## Deferred Ideas

- W3C PROV-DM compliant provenance model -- v2 (PROV-01)
- Vault provenance visualization (graph view integration) -- v2 (PROV-02)
- Vault integrity check command (`ironspec vault check`) -- v2 (TOOL-02)
- Live Obsidian/Dataview testing in CI -- considered but deferred in favor of static fixture validation

</deferred>

---

*Phase: 05-vault-dag-wiring*
*Context gathered: 2026-04-18*
