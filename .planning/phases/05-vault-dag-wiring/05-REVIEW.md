---
phase: 05-vault-dag-wiring
reviewed: 2026-04-18T00:00:00Z
depth: standard
files_reviewed: 19
files_reviewed_list:
  - src/ironspec/cli/__init__.py
  - src/ironspec/cli/vault.py
  - src/ironspec/emitters/_conventions_emit.py
  - src/ironspec/emitters/gsd.py
  - src/ironspec/models/base.py
  - src/ironspec/parsers/_conventions.py
  - src/ironspec/parsers/_provenance.py
  - src/ironspec/parsers/gsd.py
  - src/ironspec/parsers/speckit.py
  - src/ironspec/vault/__init__.py
  - src/ironspec/vault/stub.py
  - src/ironspec/vault/writer.py
  - tests/test_conventions.py
  - tests/test_gsd_emitter_constitution.py
  - tests/test_provenance_integration.py
  - tests/test_provenance.py
  - tests/test_vault_boundary.py
  - tests/test_vault_integration.py
  - tests/test_vault_queries.py
  - tests/test_vault_writer.py
findings:
  critical: 1
  warning: 3
  info: 5
  total: 9
status: issues_found
---

# Phase 05: Code Review Report

**Reviewed:** 2026-04-18
**Depth:** standard
**Files Reviewed:** 19
**Status:** issues_found

## Summary

The vault DAG wiring and cross-tool provenance system is substantially complete and well-structured. The boundary enforcement (`assert_vault_access`), idempotency, wikilink dual-representation, and convention emission all work correctly. One security gap exists in stub generation: `generate_stub` writes files without calling `assert_vault_access`, creating a path traversal exposure if `depends_on` values are not sanitized. Two logic bugs were found: a dead variable in the GSD parser that signals incomplete supersedes tracking for ROADMAP.md files, and the SpecKit parser never calling `registry.update()`, making its registry completely inert. Three additional code quality issues are noted.

---

## Critical Issues

### CR-01: Stub generation bypasses vault boundary check

**File:** `src/ironspec/vault/stub.py:29-30`

**Issue:** `generate_stub` constructs a path as `vault_path / "specs" / project / f"{node_id}.md"` and writes it directly without calling `assert_vault_access`. A `depends_on` entry containing `../../evil` would resolve to `vault_path/specs/../../evil.md` which is outside the vault. All other write paths go through `_write_if_changed`, which always calls `assert_vault_access` first. The stub path is also checked before writing only by `stub_check_path.exists()` (writer.py:382-383), not by a boundary check.

Node IDs produced by the parsers are slugified and safe, but `write_to_vault` accepts any `nodes: list` from external callers. A maliciously constructed IR node with `depends_on=["../../outside/file"]` would bypass the boundary check enforced everywhere else.

**Fix:**
```python
# vault/stub.py -- add boundary check before write
from ironspec.vault.writer import assert_vault_access  # or restructure to avoid circular

def generate_stub(node_id: str, vault_path: Path, project: str) -> Path:
    stub_path = vault_path / "specs" / project / f"{node_id}.md"
    assert_vault_access(stub_path, vault_path)  # raises VaultAccessError if outside
    metadata = { ... }
    ...
```

Alternatively, validate `node_id` against a safe-slug regex before constructing the path:
```python
import re
if not re.match(r'^[a-zA-Z0-9_\-\.]+$', node_id):
    raise ValueError(f"Unsafe node_id for stub generation: {node_id!r}")
```

---

## Warnings

### WR-01: Dead variable `prior` -- supersedes never set on ROADMAP raw import

**File:** `src/ironspec/parsers/gsd.py:165-168`

**Issue:** The comment says "Check for supersedes" and `prior = registry.get(rel_path)` is assigned, but `prior` is never read again. The intent -- setting `supersedes` on the roadmap raw import or SpecNode when ROADMAP.md was previously registered -- was never completed. For phase files, `prior_node_id` IS used to set `plan_node.supersedes` (line 294). The ROADMAP.md case is inconsistent: re-parsing a changed ROADMAP creates a new raw import without linking it to the previous version.

**Fix:**
```python
# After creating the raw import for roadmap:
prior = registry.get(rel_path)
prior_node_id = prior.get("node_id") if prior else None
registry.update(rel_path, raw_import.id, current_checksum)

# Then when building the SpecNode, add:
# supersedes=prior_node_id  (if prior_node_id is not None)
```
If supersedes on SpecNode is not desired, remove the dead `prior` assignment and the misleading comment.

### WR-02: SpecKit parser never calls `registry.update()` -- registry is inert

**File:** `src/ironspec/parsers/speckit.py:149, 436-438`

**Issue:** The SpecKit parser loads the registry (`Registry.load`) and saves it (`registry.save`) but never calls `registry.update()` for any parsed file. Checksums are never stored, so `registry.has_changed()` will always return True on the next invocation. The incremental-parse optimization (skip unchanged files) never activates for SpecKit projects. This is a logic error, not a design choice -- GSD has explicit `registry.update()` calls for every file type it processes.

**Fix:** After parsing each SpecKit file, call `registry.update(rel_path, node_id, checksum)`. The `checksums` dict is already computed at line 173 (`checksums = {name: file_checksum(p) for name, p in present_files.items()}`). For example:

```python
# After building constitution_node:
if constitution_path.is_file():
    registry.update(
        str(constitution_path.relative_to(root)),
        constitution_node.id,
        checksums["constitution.md"],
    )
```

### WR-03: `emitted_filenames` set does not track plan file names

**File:** `src/ironspec/emitters/gsd.py:259-284`

**Issue:** The `emitted_filenames` set is used to deduplicate context and research file names within a phase directory (lines 271-278 and 295-302). However, plan filenames (line 255: `plan_filename = f"{phase_num}-{gsd_plan_num}-PLAN.md"`) are written to the same directory without being added to `emitted_filenames`. If a malformed plan node ID produces a filename that collides with a context or research file (e.g., `01-CONTEXT.md` if the plan ID ends with `CONTEXT`), the context or research file would be deduplicated against a ghost entry while the plan file silently overwrites it.

**Fix:** Add plan filenames to `emitted_filenames` after writing:
```python
plan_path.write_text(plan_content, encoding="utf-8")
result.output_files.append(str(plan_path))
emitted_filenames.add(plan_filename)  # add this line
```

---

## Info

### IN-01: Dead code -- `plan_num` computed but never used

**File:** `src/ironspec/emitters/gsd.py:251`

**Issue:** `plan_num = str(plan_data.get("wave", "01")).zfill(2)` is assigned but `gsd_plan_num` is used for the filename instead. `plan_num` is never referenced after assignment.

**Fix:** Remove the unused variable:
```python
# Delete line 251:
plan_num = str(plan_data.get("wave", "01")).zfill(2)
```

### IN-02: Misleading test name -- expects no raise but name says "raises"

**File:** `tests/test_vault_boundary.py:58-63`

**Issue:** `test_path_exactly_at_specs_raises` calls `assert_vault_access` without `pytest.raises`, meaning the test expects no exception. The comment inside the test confirms this: "This is inside specs/, so it should pass". The method name communicates the opposite of what the test asserts.

**Fix:** Rename to `test_path_exactly_at_specs_passes` to match actual behavior.

### IN-03: Auto-detection tie-breaking is undocumented

**File:** `src/ironspec/cli/vault.py:59`

**Issue:** When both GSD and SpecKit return the same confidence level, `gsd_n >= speckit_n` silently favors GSD. This implicit tie-break policy is not documented in the function, option help text, or comments.

**Fix:** Add a comment:
```python
elif gsd_n >= speckit_n:
    # Tie-break: GSD wins when confidence is equal
    tool = "gsd"
```

### IN-04: `rstrip(",")` calls in provenance parser are dead defensive code

**File:** `src/ironspec/parsers/_provenance.py:38-40`

**Issue:** The regex `r"\*IronSpec Provenance: source_tool=(\S+), node=(\S+), schema=(\S+)\*"` uses literal `, ` separators between groups. `\S+` stops at the space, so captured groups never include trailing commas. The `rstrip(",")` calls on all three groups are dead code -- they never strip anything.

**Fix:** Remove the three `.rstrip(",")` calls to reduce noise:
```python
return {
    "source_tool": match.group(1),
    "node_id": match.group(2),
    "schema_version": match.group(3),
}
```

### IN-05: Double file reads in Q17 test

**File:** `tests/test_vault_queries.py:261`

**Issue:** The list comprehension calls `read_frontmatter(f)` twice per file -- once in the filter condition and once in the tuple construction. For the fixture set size this is harmless, but the pattern is wasteful and could mask bugs if the two reads produce different results.

**Fix:**
```python
all_specs = []
for f in spec_files:
    fm, _ = read_frontmatter(f)
    if fm.get("type") == "spec":
        all_specs.append((f, fm))
assert len(all_specs) > 0
```

---

_Reviewed: 2026-04-18_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
