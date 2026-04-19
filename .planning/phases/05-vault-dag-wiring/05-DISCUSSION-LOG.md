# Phase 5: Vault DAG Wiring - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md -- this log preserves the alternatives considered.

**Date:** 2026-04-18
**Phase:** 05-vault-dag-wiring
**Areas discussed:** Cross-tool provenance model, Constitution/conventions overlap, Vault path structure & wikilinks, Test vault & Dataview validation, Vault writer API design, Warning report nodes, assert_vault_access implementation, GSD convention file discovery

---

## Cross-tool provenance model

| Option | Description | Selected |
|--------|-------------|----------|
| Supersedes chain with origin_id | Re-parsed IR node gets supersedes + origin_id. Vault renders wikilink chain. | Yes |
| Separate lineage node | Dedicated translation-record node linking source, emitted file, re-parsed node. | |
| Emitter-side breadcrumb only | Parser reads existing footer on re-import, populates derived_from/supersedes. | |

**User's choice:** Supersedes chain with origin_id
**Notes:** Simple, uses existing IR fields.

| Option | Description | Selected |
|--------|-------------|----------|
| Auto-deprecate original | Set status=deprecated on original when cross-tool re-import supersedes it. | Yes |
| Leave original status unchanged | Supersedes link exists but original keeps current status. | |
| Mark as 'superseded' (new status) | Distinct status for 'superseded by re-import' vs 'deprecated by choice'. | |

**User's choice:** Auto-deprecate original

| Option | Description | Selected |
|--------|-------------|----------|
| Parse provenance footer | Emitters already write footers with IR node ID. Parser reads on re-import. | Yes |
| Registry lookup by content hash | Hash re-imported content, check registry for similar nodes. | |
| Require explicit --supersedes flag | User passes original node ID when re-importing. | |

**User's choice:** Parse provenance footer

---

## Constitution / conventions overlap

| Option | Description | Selected |
|--------|-------------|----------|
| ConstitutionNode stays as-is in vault | Constitution lives in vault only, doesn't produce GSD-native artifacts. | |
| Emit as CLAUDE.md / constitution file | Constitution principles become standalone file in GSD project. | |
| Bidirectional mapping layer | Constitution <-> conventions recognized as same concept. Vault maps between them. | Yes |

**User's choice:** Bidirectional mapping layer

| Option | Description | Selected |
|--------|-------------|----------|
| Vault-level only | Phase 5 establishes vault wiring only. Actual GSD convention emit is future. | |
| Full emit support now | Build GSD emitter extension for ConstitutionNode -> convention files in Phase 5. | Yes |
| Research-only stub | Document mapping but don't implement. | |

**User's choice:** Full emit support now

| Option | Description | Selected |
|--------|-------------|----------|
| ConstitutionNode | GSD conventions map to ConstitutionNode. Same type as SpecKit constitutions. | Yes |
| New ConventionsNode type | Distinct node type for conventions vs constitutions. | |
| ContextNode with convention tag | Reuse ContextNode with extensions marking it as convention-type. | |

**User's choice:** ConstitutionNode

| Option | Description | Selected |
|--------|-------------|----------|
| Add to Phase 5 scope | GSD parser extension is natural part of vault DAG wiring. | Yes |
| Separate Phase 5.1 insert | Decimal phase for GSD convention parsing. | |
| Backlog for v2 | Only parse conventions already as ConstitutionNodes from SpecKit. | |

**User's choice:** Add to Phase 5 scope

---

## GSD convention file discovery

**User's input:** Priority chain -- `.planning/codebase/` files (CONVENTIONS.md, ARCHITECTURE.md, STACK.md) are primary. Fallback to CLAUDE.md, AGENTS.md, .claude/CLAUDE.md, README.md conventions section ONLY if primary doesn't exist. Convention files detected but NOT parsed by default.

| Fallback source | Selected |
|-----------------|----------|
| CLAUDE.md (project root) | Yes |
| AGENTS.md (project root) | Yes |
| .claude/CLAUDE.md | Yes |
| README.md conventions section | Yes |

---

## Vault path structure & wikilinks

| Option | Description | Selected |
|--------|-------------|----------|
| Per-project subdirectories | specs/my-project/... Scales for multi-project vaults. | Yes |
| Flat under specs/ | All nodes in specs/ regardless of project. | |
| Source-tool subdirectories | specs/gsd/..., specs/speckit/.... | |

**User's choice:** Per-project subdirectories

| Option | Description | Selected |
|--------|-------------|----------|
| Frontmatter arrays + inline wikilinks | Both frontmatter and body [[wikilinks]]. Dataview + graph view. | Yes |
| Frontmatter only | No inline links in body. | |
| Inline wikilinks only | No frontmatter arrays for edges. | |

**User's choice:** Frontmatter arrays + inline wikilinks

| Option | Description | Selected |
|--------|-------------|----------|
| Minimal frontmatter + placeholder body | id, title, status=stub, type=spec. Short placeholder text. | Yes |
| Frontmatter only, empty body | Minimal frontmatter, no body. | |
| Rich stub with referencing nodes listed | Dataview query in stub showing what references it. | |

**User's choice:** Minimal frontmatter + placeholder body

---

## Vault writer API design

| Option | Description | Selected |
|--------|-------------|----------|
| write_to_vault(nodes, vault_path, project) | Function-based API returning VaultWriteResult. | Yes |
| VaultWriter class with config | Class-based with configurable behavior. | |
| Per-node write function | write_node_to_vault() for single nodes. | |

**User's choice:** write_to_vault function

| Option | Description | Selected |
|--------|-------------|----------|
| Overwrite-if-changed | Hash comparison, skip unchanged, overwrite changed. | Yes |
| Always overwrite | Write every time. | |
| Fail if exists | Refuse to overwrite without --force. | |

**User's choice:** Overwrite-if-changed

---

## Warning report nodes (VALT-08)

| Option | Description | Selected |
|--------|-------------|----------|
| One per write_to_vault call | Single report aggregating all warnings from the batch. | Yes |
| One per node with warnings | Individual report per node. | |
| Only on error-severity | Report only for errors, not info/warn. | |

**User's choice:** One per write_to_vault call

---

## assert_vault_access implementation

| Option | Description | Selected |
|--------|-------------|----------|
| Strict path prefix + symlink resolution | Resolve to absolute, resolve symlinks, check prefix. VaultAccessError on violation. | Yes |
| Simple string prefix check | String startswith check. Fast but vulnerable to symlink/traversal. | |
| OS-level sandboxing | chroot-like isolation. Most secure but platform-dependent. | |

**User's choice:** Strict path prefix + symlink resolution

---

## Test vault & Dataview validation

| Option | Description | Selected |
|--------|-------------|----------|
| Static fixture vault + assertion scripts | Python tests verify frontmatter/wikilinks without live Obsidian. | Yes |
| Live Obsidian vault testing | Spin up Obsidian with Dataview, execute queries. | |
| Query contract tests only | Test vault writer output structure, trust Dataview. | |

**User's choice:** Static fixture vault + assertion scripts (corrected from initial live testing selection)

| Option | Description | Selected |
|--------|-------------|----------|
| Real imports + synthetic edges | This project's .planning/ + synthetic edge patterns. | Yes |
| Fully synthetic vault | All test nodes are synthetic. | |
| Import all Gate 2 specs | Full pipeline on all Gate 2 test specs. | |

**User's choice:** Real imports from this project + synthetic edges

---

## Claude's Discretion

- Internal package layout for vault writer
- VaultWriteResult detailed fields
- Handling vault files not written by ironspec
- Dataview query adjustment for per-project paths
- Template generation vs static templates
