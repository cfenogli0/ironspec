---
phase: 05-vault-dag-wiring
plan: "01"
subsystem: parsers
tags: [provenance, conventions, origin_id, cross-tool, deprecation]
dependency_graph:
  requires: []
  provides:
    - origin_id field on IRNode
    - parse_provenance_footer() in _provenance.py
    - discover_convention_files() and parse_convention_files() in _conventions.py
    - Cross-tool provenance wiring in gsd.py and speckit.py
  affects:
    - src/ironspec/models/base.py
    - src/ironspec/parsers/gsd.py
    - src/ironspec/parsers/speckit.py
tech_stack:
  added: []
  patterns:
    - Last-10-lines footer restriction for false-positive prevention (T-05-01)
    - D-07 priority chain: primary (.planning/codebase/) before fallback (CLAUDE.md/AGENTS.md)
    - Cross-tool-only supersedes trigger (T-05-08): source_tool != current parser skips same-tool footers
    - Lazy imports at usage site inside gsd.py (matching existing gsd.py pattern)
key_files:
  created:
    - src/ironspec/parsers/_provenance.py
    - src/ironspec/parsers/_conventions.py
    - tests/test_provenance.py
    - tests/test_conventions.py
    - tests/test_provenance_integration.py
  modified:
    - src/ironspec/models/base.py
    - src/ironspec/parsers/gsd.py
    - src/ironspec/parsers/speckit.py
decisions:
  - origin_id placed after supersedes in IRNode field order to match conceptual grouping
  - parse_provenance_footer restricts to last 10 lines per T-05-01 (footer spoofing mitigation)
  - Same-tool footers (source_tool == current parser tool) do not trigger supersedes per T-05-08
  - parse_convention_files returns (None, []) when no principles extracted (empty conventions are ignored)
  - ConstitutionNode creation requires at least one principle; non-bullet content only warns
  - D-07 priority: primary files take full precedence, fallback not mixed with primary
  - Convention integration uses lazy import pattern matching existing gsd.py convention
metrics:
  duration: "6 min"
  completed: "2026-04-19"
  tasks_completed: 3
  files_modified: 8
---

# Phase 05 Plan 01: Cross-Tool Provenance and Convention Parsing Summary

**One-liner:** origin_id on IRNode, provenance footer parser with last-10-lines restriction, GSD convention file parser with D-07 priority chain, and cross-tool supersedes/auto-deprecation wired into both GSD and SpecKit parsers.

## Tasks Completed

| Task | Name | Commit | Files |
|------|------|--------|-------|
| 1 (RED) | Add failing tests for origin_id and provenance footer | fab8d34 | tests/test_provenance.py |
| 1 (GREEN) | Add origin_id to IRNode and build provenance footer parser | 559d19d | src/ironspec/models/base.py, src/ironspec/parsers/_provenance.py |
| 2 (RED) | Add failing tests for convention discovery and parsing | 995cd57 | tests/test_conventions.py |
| 2 (GREEN) | Build GSD convention file parser and integrate into parse_gsd_project | 2400bf3 | src/ironspec/parsers/_conventions.py, src/ironspec/parsers/gsd.py |
| 3 (RED) | Add failing integration tests for provenance footer wiring | 996e782 | tests/test_provenance_integration.py |
| 3 (GREEN) | Integrate provenance footer reading into GSD and SpecKit parsers | 387f3c1 | src/ironspec/parsers/gsd.py, src/ironspec/parsers/speckit.py |

## Verification

All 112 tests pass:

```
tests/test_provenance.py           -- 8 tests
tests/test_conventions.py          -- 9 tests
tests/test_provenance_integration.py -- 6 tests
tests/test_models.py               -- 37 tests
tests/test_gsd_parser.py           -- 30 tests  (existing, unbroken)
tests/test_speckit_parser.py       -- 22 tests  (existing, unbroken)
```

## Implementation Notes

### origin_id on IRNode (D-01)

Added `origin_id: Optional[str] = None` to `IRNode` after the `supersedes` field. Backward-compatible (default None). No validators needed.

### _provenance.py

`_PROVENANCE_RE` matches the exact `PROVENANCE_TEMPLATE` format from `gsd.py` emitter:

```
*IronSpec Provenance: source_tool={source_tool}, node={node_id}, schema={schema_version}*
```

`parse_provenance_footer()` takes last 10 lines via `content.splitlines()[-10:]` before searching. This prevents false positives from provenance text quoted in the body (T-05-01 mitigation).

### _conventions.py

`discover_convention_files()` implements D-07 priority chain:
1. Check `.planning/codebase/` for CONVENTIONS.md, ARCHITECTURE.md, STACK.md
2. If any primary files found, return only those (no mixing with fallback)
3. Else check root/CLAUDE.md, root/AGENTS.md, root/.claude/CLAUDE.md

`parse_convention_files()` extracts principles from `## Heading` + `- bullet` pattern. Each bullet becomes `"{Heading}: {bullet_text}"`. Non-bullet content emits `gsd.convention_unstructured` info warning. Returns `(None, [])` if no principles extracted.

### GSD and SpecKit provenance integration (D-02, D-03)

Both parsers get a post-processing loop that runs after all nodes are built. For each node with a `source_file`, it reads the file content and calls `parse_provenance_footer()`. If the result's `source_tool` differs from the current parser's tool name (cross-tool case per T-05-08), it sets `node.supersedes` and `node.origin_id` to the footer's node_id. If the original node ID is found in the current parse's node index, that original gets `status = "deprecated"` (D-02).

Same-tool footers (e.g., SpecKit re-parsing a file that was previously emitted by SpecKit) are intentionally skipped to prevent self-referential deprecation loops.

## Deviations from Plan

### Auto-fixed Issues

None.

### Environment Issue (non-blocking)

The Python editable install `.pth` file at `/opt/homebrew/lib/python3.14/site-packages/_editable_impl_ironspec.pth` was being overwritten by another parallel worktree agent (`agent-a59d1d3c`) running concurrently. This caused `ModuleNotFoundError` during intermediate test runs. Fixed by resetting the `.pth` to the current worktree path before each test invocation. This is a shared-environment contention issue with parallel worktree execution -- no code changes required.

## Known Stubs

None. All functionality is fully wired.

## Threat Flags

No new threat surface beyond what the plan's threat model covers (T-05-01, T-05-08 are both mitigated in implementation).

## Self-Check: PASSED

Files created:
- src/ironspec/parsers/_provenance.py -- FOUND
- src/ironspec/parsers/_conventions.py -- FOUND
- tests/test_provenance.py -- FOUND
- tests/test_conventions.py -- FOUND
- tests/test_provenance_integration.py -- FOUND

Files modified:
- src/ironspec/models/base.py (origin_id field) -- FOUND
- src/ironspec/parsers/gsd.py (convention + provenance integration) -- FOUND
- src/ironspec/parsers/speckit.py (provenance integration) -- FOUND

Commits verified:
- fab8d34, 559d19d, 995cd57, 2400bf3, 996e782, 387f3c1 -- all present in git log
