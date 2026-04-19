---
phase: 05-vault-dag-wiring
fixed_at: 2026-04-18T00:00:00Z
review_path: .planning/phases/05-vault-dag-wiring/05-REVIEW.md
iteration: 1
findings_in_scope: 9
fixed: 9
skipped: 0
status: all_fixed
---

# Phase 05: Code Review Fix Report

**Fixed at:** 2026-04-18
**Source review:** .planning/phases/05-vault-dag-wiring/05-REVIEW.md
**Iteration:** 1

**Summary:**
- Findings in scope: 9
- Fixed: 9
- Skipped: 0

## Fixed Issues

### CR-01: Stub generation bypasses vault boundary check

**Files modified:** `src/ironspec/vault/stub.py`
**Commit:** 4c8369d
**Applied fix:** Added `_SAFE_NODE_ID_RE` compiled regex and a validation guard at the top of `generate_stub`. If `node_id` contains any character outside `[a-zA-Z0-9_\-.]`, a `ValueError` is raised before the path is constructed. Used regex approach rather than importing `assert_vault_access` from `writer.py` to avoid the circular import (`writer.py` imports `stub.py`).

### WR-01: Dead variable `prior` -- supersedes never set on ROADMAP raw import

**Files modified:** `src/ironspec/parsers/gsd.py`
**Commit:** 4364b40
**Applied fix:** Removed the dead `prior = registry.get(rel_path)` assignment and the misleading `# Check for supersedes` comment. The `registry.update()` call immediately after was correct and retained. The ROADMAP supersedes path is not yet implemented; removing the dead code makes that clear without leaving a false signal.

### WR-02: SpecKit parser never calls `registry.update()` -- registry is inert

**Files modified:** `src/ironspec/parsers/speckit.py`
**Commit:** 39038e0
**Applied fix:** Added four `registry.update()` calls using the already-computed `checksums` dict:
- After `constitution_node` is appended: uses `constitution_node.id` as the node ID.
- After `technical-plan.md` constraints are extracted: uses `raw_import_id` (no aggregating node for tech-plan).
- After the spec feature loop: uses the deterministic `speckit-{project_slug}-spec` ID.
- After `tasks.md` is parsed: uses `raw_import_id` (tasks produce many nodes, not one).

### WR-03: `emitted_filenames` set does not track plan file names

**Files modified:** `src/ironspec/emitters/gsd.py`
**Commit:** c653d5b
**Applied fix:** Moved the `emitted_filenames: set[str] = set()` initialization to before the plan-emission loop (was after it), and added `emitted_filenames.add(plan_filename)` after each plan file is written. This ensures plan filenames participate in collision deduplication alongside context and research files. IN-01 (dead `plan_num` variable) was fixed in the same commit since it touched the same block.

### IN-01: Dead code -- `plan_num` computed but never used

**Files modified:** `src/ironspec/emitters/gsd.py`
**Commit:** c653d5b
**Applied fix:** Removed `plan_num = str(plan_data.get("wave", "01")).zfill(2)` line. The `plan_data = _ext_data(plan)` line immediately above was retained since it may be used in future extensions. Fixed in same commit as WR-03 (same file, adjacent lines).

### IN-02: Misleading test name -- expects no raise but name says "raises"

**Files modified:** `tests/test_vault_boundary.py`
**Commit:** 3be8fa6
**Applied fix:** Renamed `test_path_exactly_at_specs_raises` to `test_path_exactly_at_specs_passes` to match the actual test behavior (no `pytest.raises`, call expected to succeed).

### IN-03: Auto-detection tie-breaking is undocumented

**Files modified:** `src/ironspec/cli/vault.py`
**Commit:** c9362c5
**Applied fix:** Added `# Tie-break: GSD wins when confidence is equal` comment on the `elif gsd_n >= speckit_n:` branch.

### IN-04: `rstrip(",")` calls in provenance parser are dead defensive code

**Files modified:** `src/ironspec/parsers/_provenance.py`
**Commit:** 10ba8cd
**Applied fix:** Removed `.rstrip(",")` from all three `match.group()` return values. The regex uses `, ` literal separators so `\S+` groups never capture trailing commas.

### IN-05: Double file reads in Q17 test

**Files modified:** `tests/test_vault_queries.py`
**Commit:** d212450
**Applied fix:** Replaced the list comprehension that called `read_frontmatter(f)` twice per file (once in filter, once in value) with an explicit loop that reads once per file, stores the result, then conditionally appends.

---

_Fixed: 2026-04-18_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 1_
