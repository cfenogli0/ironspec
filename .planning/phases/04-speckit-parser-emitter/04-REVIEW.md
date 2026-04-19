---
phase: 04-speckit-parser-emitter
reviewed: 2026-04-18T12:00:00Z
depth: standard
files_reviewed: 16
files_reviewed_list:
  - src/ironspec/parsers/speckit.py
  - src/ironspec/parsers/_specification.py
  - src/ironspec/parsers/_constitution.py
  - src/ironspec/parsers/_tasks.py
  - src/ironspec/parsers/_technical_plan.py
  - src/ironspec/parsers/__init__.py
  - src/ironspec/emitters/speckit.py
  - src/ironspec/emitters/_specification.py
  - src/ironspec/emitters/_constitution.py
  - src/ironspec/emitters/_tasks.py
  - src/ironspec/emitters/_technical_plan.py
  - src/ironspec/emitters/__init__.py
  - tests/conftest.py
  - tests/test_speckit_parser.py
  - tests/test_speckit_emitter.py
  - tests/test_speckit_roundtrip.py
findings:
  critical: 0
  warning: 3
  info: 4
  total: 7
status: issues_found
---

# Phase 4: Code Review Report

**Reviewed:** 2026-04-18T12:00:00Z
**Depth:** standard
**Files Reviewed:** 16
**Status:** issues_found

## Summary

The SpecKit parser and emitter implementation is well-structured with clear separation of concerns across submodules. The round-trip testing strategy is thorough. No critical security or crash-level bugs were found. Three warnings relate to potential bugs in edge case handling and one missing error propagation path. Four informational items address code quality.

## Warnings

### WR-01: Potential AttributeError on `phase_node.goal` when goal is None

**File:** `src/ironspec/emitters/_specification.py:61`
**Issue:** The emitter compares `phase_node.context.strip() != phase_node.goal.strip()`, but if `phase_node.goal` is `None` or an empty string defaulting to `None` from the model, calling `.strip()` on `None` raises `AttributeError`. The `PhaseNode` model likely defaults goal to `""`, but if a node is constructed externally with `goal=None`, this crashes.
**Fix:**
```python
if phase_node.context and phase_node.goal and phase_node.context.strip() != phase_node.goal.strip():
```

### WR-02: Registry updated but entries never written during parse

**File:** `src/ironspec/parsers/speckit.py:148-406`
**Issue:** The parser loads the registry (line 149), computes checksums (line 173), prunes stale entries (line 405), and saves (line 406), but never calls `registry.update()` to write the current file entries into the registry. After `prune()` removes entries not in `seen_paths`, the registry is saved empty (or with only entries from previous runs that happen to still match). On the next parse, `registry.has_changed()` will always return `True` because no entries exist. The registry provides no caching benefit.
**Fix:** Add `registry.update()` calls for each present file after computing checksums:
```python
for name, p in present_files.items():
    rel = str(p.relative_to(root))
    registry.update(rel, raw_import_id, checksums[name])
```

### WR-03: `_ext_data` helper duplicated across 3 emitter modules

**File:** `src/ironspec/emitters/_specification.py:8-18`, `src/ironspec/emitters/_tasks.py:8-18`, `src/ironspec/emitters/_technical_plan.py:8-18`
**Issue:** The `_ext_data()` function is copy-pasted identically across three emitter submodules. If one copy is updated (e.g., to handle a new extensions format), the others will silently diverge, causing inconsistent behavior for different output files. This is a latent bug vector, not just a style issue.
**Fix:** Extract `_ext_data` into a shared utility, e.g., `src/ironspec/emitters/_utils.py`, and import from there. The GSD emitter's `gsd.py` also exports `_ext_data` (already imported in `speckit.py` line 22), so unifying on that single definition would work.

## Info

### IN-01: Unused `warnings` variable in `emit_specification`

**File:** `src/ironspec/emitters/_specification.py:35`
**Issue:** `warnings: list[EmitWarning] = []` is declared but never populated or returned. The function returns only `str`, not a tuple. This dead variable suggests either incomplete implementation or a leftover from refactoring.
**Fix:** Remove the unused `warnings` list, or change the return type to `tuple[str, list[EmitWarning]]` to match the pattern used by `emit_constitution`, `emit_tasks`, and `emit_technical_plan`.

### IN-02: `_project_slug` called twice when specification.md exists

**File:** `src/ironspec/parsers/speckit.py:180,191`
**Issue:** `_project_slug(root)` is called on line 180 to set a default, then overwritten on line 191 with `_project_slug(root, spec_title)` when spec_path exists. The first call result is always discarded when the specification file is present. Minor redundancy.
**Fix:** Initialize `project_slug` to `None` and call `_project_slug` once after determining `spec_title`.

### IN-03: `extract_features` fallback path does not handle heading without newline

**File:** `src/ironspec/parsers/_specification.py:97`
**Issue:** In the fallback (heuristic) feature extraction path, `body.index("\n", pos)` will raise `ValueError` if the heading is the last line of the file with no trailing newline. The `if "\n" in body[pos:]` guard handles it, but the `else` branch sets `heading_end = len(body)`, which means `feature_body = body[len(body):next_h2]` produces an empty string. The feature body would be lost. This is an uncommon edge case (file ending with a bare h2 and no content), so impact is low.
**Fix:**
```python
newline_idx = body.find("\n", pos)
heading_end = (newline_idx + 1) if newline_idx != -1 else len(body)
```

### IN-04: `TestRoundTripFieldPreservation._parse_and_roundtrip` leaks temp directories

**File:** `tests/test_speckit_roundtrip.py:159`
**Issue:** `tempfile.mkdtemp()` creates a temporary directory that is never cleaned up. Each test run leaves behind orphaned directories in the system temp folder.
**Fix:** Use `tmp_path` pytest fixture or wrap with `tempfile.TemporaryDirectory()` context manager:
```python
with tempfile.TemporaryDirectory(prefix="ironspec-rt-preservation-") as work_str:
    work = Path(work_str)
    emit_speckit(original, work, overwrite=True)
    round_tripped = parse_speckit_project(work)
```

---

_Reviewed: 2026-04-18T12:00:00Z_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: standard_
