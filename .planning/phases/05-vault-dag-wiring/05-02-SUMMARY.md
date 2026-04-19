---
phase: 05-vault-dag-wiring
plan: "02"
subsystem: vault
tags: [obsidian, wikilinks, dag, boundary-enforcement, idempotency, stubs]

requires:
  - phase: 02-core-infrastructure
    provides: IRNode Pydantic models, write_frontmatter/read_frontmatter I/O helpers
  - phase: 03-gsd-parser-emitter
    provides: EmitWarning model, EmitResult pattern
  - phase: 04-speckit-parser-emitter
    provides: ConstitutionNode, SpecNode, ContextNode usage patterns

provides:
  - src/ironspec/vault/ package with write_to_vault entry point
  - VaultAccessError and assert_vault_access for symlink-safe boundary enforcement
  - VaultWriteResult dataclass tracking written/skipped/stubs/warnings
  - Path routing for all 7 node types per D-09
  - Dual-representation wikilinks (frontmatter arrays + [[wikilinks]] in body) per D-10
  - Stub generation for missing dependency targets per D-11
  - Content-hash idempotency (skip unchanged files) per D-13
  - Warning report aggregation per write_to_vault call per D-14
  - Vault boundary enforcement (symlink + traversal safe) per D-15

affects: [05-vault-dag-wiring, 06-cli-vault-command, dataview-queries]

tech-stack:
  added: []
  patterns:
    - "Two-pass write: nodes first, then stubs for missing dep targets"
    - "Content-hash idempotency: sha256 compare before write"
    - "assert_vault_access with Path.resolve() on both sides before every write"
    - "Dual-representation edges: frontmatter list + [[wikilink]] body section"

key-files:
  created:
    - src/ironspec/vault/__init__.py
    - src/ironspec/vault/writer.py
    - src/ironspec/vault/stub.py
    - tests/test_vault_boundary.py
    - tests/test_vault_writer.py
  modified: []

key-decisions:
  - "Boundary check uses Path.resolve() on both vault_path and target before relative_to() comparison -- prevents both ../traversal and symlink escapes with a single guard (T-05-03, T-05-04)"
  - "Content hash idempotency uses sha256 of full rendered content (frontmatter + body) -- same node written twice skips on second call"
  - "Two-pass write: pass 1 writes all nodes; pass 2 generates stubs only for IDs not written in pass 1 AND not already on disk"
  - "Stub always placed at specs/{project}/{id}.md regardless of the referencing node's type -- provides consistent lookup path"
  - "Warning report aggregates parse_warnings from all nodes in a single write_to_vault call into one report"

patterns-established:
  - "assert_vault_access called inside _write_if_changed so every write path is guarded, not just the public API"
  - "Frontmatter serialized via ruamel.yaml directly in write_to_vault (not delegating to write_frontmatter) for full content assembly before hash comparison"
  - "Body rendered as joined lines list with explicit empty-string separators for section spacing"

requirements-completed: [VALT-01, VALT-02, VALT-03, VALT-04, VALT-05, VALT-06, VALT-08]

duration: 18min
completed: 2026-04-18
---

# Phase 05 Plan 02: Vault Writer Summary

**Obsidian vault writer with path routing, dual-representation wikilinks, stub generation, content-hash idempotency, warning reports, and symlink-safe boundary enforcement for all IR node types**

## Performance

- **Duration:** 18 min
- **Started:** 2026-04-18T00:00:00Z
- **Completed:** 2026-04-18T00:18:00Z
- **Tasks:** 2
- **Files created:** 5

## Accomplishments

- Built `src/ironspec/vault/` package with `write_to_vault(nodes, vault_path, project) -> VaultWriteResult` as the primary integration point between parser output (list[AnyIRNode]) and the Obsidian vault DAG
- Implemented vault boundary enforcement via `assert_vault_access` using `Path.resolve()` on both paths before `relative_to()` comparison, blocking both `../` traversal and symlink escape attacks (T-05-03, T-05-04)
- Implemented path routing for all node types: SpecNode/PhaseNode/PlanNode/TaskNode/ResearchNode to `specs/{project}/{id}.md`, ConstitutionNode to `specs/{project}/constitutions/`, raw import ContextNode to `specs/{project}/imports/raw/`
- Implemented dual-representation wikilinks: relationship fields (depends_on, derived_from, governed_by, related, supersedes) appear in both frontmatter arrays and `[[wikilink]]` body sections
- Content-hash idempotency via SHA-256 comparison: identical content skipped, changed content overwritten
- Stub generation for missing dependency targets: status=stub, title=[Stub] {id}, filed to `specs/{project}/{id}.md`
- Warning report aggregation per call: all parse_warnings across all nodes in a batch written to `specs/{project}/reports/warn-report-{timestamp}.md`
- 21 tests across `test_vault_boundary.py` (6 tests) and `test_vault_writer.py` (15 tests), all passing

## Task Commits

1. **Task 1: Vault writer core** - `631fd82` (feat)
2. **Task 2: Integration tests** - `f8cfaa5` (test)

## Files Created/Modified

- `src/ironspec/vault/__init__.py` - Package exports: write_to_vault, VaultWriteResult, VaultAccessError
- `src/ironspec/vault/writer.py` - Core writer: assert_vault_access, _route_node, _render_body, _write_if_changed, _write_warning_report, write_to_vault
- `src/ironspec/vault/stub.py` - generate_stub for missing dependency targets
- `tests/test_vault_boundary.py` - 6 boundary tests: valid path, traversal, symlink escape, resolved symlink vault, path-at-specs-root, path-outside-specs
- `tests/test_vault_writer.py` - 15 integration tests across TestNodeRouting, TestWikilinks, TestStubGeneration, TestIdempotency, TestWarningReport

## Decisions Made

- `assert_vault_access` is called inside `_write_if_changed` (not just at the `write_to_vault` surface) so every write path through the module is guarded. The warning report writer also calls it directly before writing.
- Stubs are checked against disk (not just the in-memory nodes list) before generation, so re-runs after a partial write don't duplicate stubs.
- Frontmatter is assembled with ruamel.yaml into a full `---\n...\n---\nbody` string before hash comparison, making idempotency check accurate for the full file content.

## Deviations from Plan

None - plan executed exactly as written. All acceptance criteria satisfied.

## Issues Encountered

- The editable install pointed at a different worktree (agent-a8ceb687) initially. Resolved by reinstalling `pip install -e . --break-system-packages` from this worktree's directory before each pytest run.

## Known Stubs

None - all data flows from real IR nodes through the writer to vault files.

## Threat Flags

No new threat surface beyond what the plan's threat model covers. `assert_vault_access` mitigates T-05-03 and T-05-04. T-05-05 (node.id special chars) accepted per plan -- assert_vault_access catches resulting path escapes.

## Next Phase Readiness

- `write_to_vault` is ready for consumption by the CLI vault command (Phase 6 or Phase 5 Plan 03)
- Warning report structure matches `obsidian/templates/warning-report-and-emit-record.md` schema
- Dataview queries targeting `specs/{project}/` subdirectory structure will find nodes correctly routed by this writer

---
*Phase: 05-vault-dag-wiring*
*Completed: 2026-04-18*
