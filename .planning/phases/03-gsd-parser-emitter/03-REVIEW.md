---
phase: 03-gsd-parser-emitter
reviewed: 2026-04-16T22:00:00Z
depth: deep
files_reviewed: 23
files_reviewed_list:
  - src/ironspec/parsers/gsd.py
  - src/ironspec/parsers/_plan.py
  - src/ironspec/parsers/_roadmap.py
  - src/ironspec/parsers/_registry.py
  - src/ironspec/parsers/__init__.py
  - src/ironspec/emitters/gsd.py
  - src/ironspec/emitters/_plan.py
  - src/ironspec/emitters/_roadmap.py
  - src/ironspec/emitters/__init__.py
  - src/ironspec/testing/round_trip.py
  - src/ironspec/models/base.py
  - src/ironspec/models/__init__.py
  - src/ironspec/models/warnings.py
  - src/ironspec/models/spec.py
  - src/ironspec/models/task.py
  - src/ironspec/models/plan.py
  - src/ironspec/models/context.py
  - src/ironspec/models/research.py
  - src/ironspec/models/phase.py
  - src/ironspec/validate/schema.py
  - src/ironspec/cli/__init__.py
  - src/ironspec/cli/main.py
  - src/ironspec/io/frontmatter.py
  - tests/test_gsd_parser.py
  - tests/test_gsd_roundtrip.py
  - tests/test_cli.py
  - tests/test_models.py
  - tests/test_io.py
  - tests/conftest.py
findings:
  critical: 3
  warning: 8
  info: 5
  total: 16
status: issues_found
---

# Phase 03: Code Review Report

**Reviewed:** 2026-04-16
**Depth:** deep (cross-file analysis)
**Files Reviewed:** 23 source + 5 test files
**Status:** issues_found

## Summary

The ironspec codebase is well-structured with clear separation between parsing, emission, and model layers. The round-trip test harness is a strong correctness safeguard, and the Pydantic model hierarchy with discriminated union dispatch is clean. The test suite covers the core happy paths and several edge cases.

Three critical issues found: an XML entity expansion (billion-laughs) vector in the task block parser, a double-checksum inconsistency between registry and raw import nodes, and an unguarded `NoneType` subscript on corrupted registry data. Eight warnings cover logic bugs (dead code in emitter, filename collisions, fragile string splitting, unreachable guards), missing cleanup, and a destructive `rmtree` without safety checks. Five info items address code duplication, dead code, and hardcoded developer paths in tests.

## Critical Issues

### CR-01: XML entity expansion (billion-laughs) vector in task parser

**File:** `src/ironspec/parsers/_plan.py:172`
**Issue:** `ET.fromstring(escaped)` parses user-authored XML task blocks from PLAN.md files. While Python's `xml.etree.ElementTree` does not support external entities, it does process internal entity declarations. A crafted `<!DOCTYPE>` block at the start of a `<task>` element can define recursive entities (billion-laughs attack) that cause exponential memory/CPU consumption. The `_escape_bare_angles` function escapes `<`, `>`, and `&` only on non-tag lines (lines 83-86), but a `<!DOCTYPE ...>` line starts with `<` followed by `!`, which is not a known tag, so the `<` would be escaped to `&lt;`. This means the current escaping logic accidentally mitigates this attack in most cases. However, if the DOCTYPE declaration appears on the same line as a known opening tag (e.g., embedded after `<task ...>`), the escaping may not apply. The mitigation is accidental and fragile.
**Fix:** Use `defusedxml.ElementTree` as a drop-in replacement:
```python
import defusedxml.ElementTree as ET
# or at minimum:
from xml.etree.ElementTree import XMLParser
parser = XMLParser()
root = ET.fromstring(escaped, parser=parser)
```

### CR-02: Double-checksum computes different hashes for same file

**File:** `src/ironspec/parsers/_registry.py:54-70`
**Issue:** `file_checksum()` (line 56) hashes raw bytes via `path.read_bytes()`. `create_raw_import()` (line 69-70) reads the file as UTF-8 text then re-encodes to compute a second checksum: `hashlib.sha256(content.encode("utf-8")).hexdigest()`. For files with a UTF-8 BOM (0xEF 0xBB 0xBF), `read_bytes()` includes the BOM in the hash while `read_text(encoding="utf-8")` strips it, causing the two checksums to diverge. The registry uses `file_checksum` for change detection (called in `gsd.py:152,263`), while `create_raw_import` stores the re-encoded checksum in `extensions.data.checksum`. This means the registry checksum and the extensions checksum can disagree for the same file, potentially causing the registry to see a file as "changed" on every parse when it has a BOM, creating duplicate raw import nodes on each run.
**Fix:** Use raw bytes consistently in both functions:
```python
def create_raw_import(source_path, project_slug, rel_path):
    raw_bytes = source_path.read_bytes()
    content = raw_bytes.decode("utf-8")
    checksum = hashlib.sha256(raw_bytes).hexdigest()  # Match file_checksum()
```

### CR-03: Unguarded `NoneType` subscript on corrupted registry

**File:** `src/ironspec/parsers/gsd.py:154`
**Issue:** When `registry.has_changed(rel_path, current_checksum)` returns False, line 154 does `registry.get(rel_path)["node_id"]`. The `has_changed` method returns False when `entry is not None and checksum matches`. But `registry.get()` returns the raw dict from `self._data`, and if the registry JSON was manually edited or corrupted (entry exists but missing `"node_id"` key), this raises `KeyError`. Similarly, the pattern at line 268-270 does `prior_entry = registry.get(rel_path)` then `if prior_entry: phase_children.append(prior_entry["node_id"])` -- same `KeyError` risk on corrupted data.
**Fix:** Add defensive access:
```python
entry = registry.get(rel_path)
if entry and "node_id" in entry:
    roadmap_raw_import_id = entry["node_id"]
else:
    # Treat as changed if registry is corrupt
    ...
```

## Warnings

### WR-01: `emit_plan()` overwrites `fm["phase"]` three times -- dead code

**File:** `src/ironspec/emitters/_plan.py:45-60`
**Issue:** `fm["phase"]` is assigned on line 45, overwritten on line 54, then overwritten again on line 60. The first two assignments are dead code. Lines 47-48 and 56-57 contain `pass` statements after comments describing unimplemented logic. The final value at line 60 is `gsd_data.get("phase_slug", f"{phase_num}")`, which may not match the original `phase:` frontmatter format (the parser reads `phase: 01-foundation` but the emitter may write `phase: foundation` without the number prefix).
**Fix:** Remove dead assignments, keep only the intended final form:
```python
phase_slug = gsd_data.get("phase_slug", "")
fm["phase"] = f"{phase_num}-{phase_slug}" if phase_slug else phase_num
```

### WR-02: `shutil.rmtree` on overwrite without safety check

**File:** `src/ironspec/emitters/gsd.py:117`
**Issue:** When `overwrite=True`, `shutil.rmtree(planning)` recursively deletes the `.planning/` directory with no sanity check. If `output_path` is accidentally set to a wrong location (e.g., the source project root during testing), this silently destroys the original `.planning/` directory.
**Fix:** Add a guard:
```python
if overwrite and planning.exists():
    if not (planning / "phases").is_dir() and not (planning / "ROADMAP.md").is_file():
        raise ValueError(f"Refusing to delete {planning}: not a .planning directory")
    shutil.rmtree(planning)
```

### WR-03: Auxiliary file name collision when multiple nodes share source_type

**File:** `src/ironspec/emitters/gsd.py:257-269`
**Issue:** `_source_type_to_filename()` (line 82) maps source types to fixed filenames per phase. If a phase has two `ContextNode` instances both with `source_type="context"` and no `source_file` set, the emitter silently overwrites the first file with the second. The `index` parameter exists on the function signature but is never passed by callers. The current code at lines 260-261 mitigates this for nodes with `source_file` set (preserving original filename), but nodes without `source_file` will collide.
**Fix:** Pass the index parameter or track emitted filenames to detect collisions.

### WR-04: `parse_gsd_phase` hardcodes directory depth assumption

**File:** `src/ironspec/parsers/gsd.py:425`
**Issue:** `root = phase_dir.parent.parent.parent` assumes the phase directory is always exactly 3 levels deep (`<root>/.planning/phases/<phase>/`). If called with a different nesting structure, `relative_to(root)` on line 447 will raise `ValueError`.
**Fix:** Accept `root` as an optional parameter:
```python
def parse_gsd_phase(phase_dir: Path, root: Path | None = None) -> list:
    if root is None:
        root = phase_dir.parent.parent.parent
```

### WR-05: `round_trip_test` leaks temp directories

**File:** `src/ironspec/testing/round_trip.py:269-276`
**Issue:** Three temp directories are created per call (lines 270, 275, 276) and none are cleaned up. The `cleanup` variable is assigned twice (lines 269, 271) but never read. Each call to `round_trip_test` leaks directories that accumulate in CI.
**Fix:** Use `tempfile.TemporaryDirectory` context manager.

### WR-06: Registry never prunes deleted files

**File:** `src/ironspec/parsers/_registry.py:15-51`
**Issue:** The registry grows monotonically. Deleted or renamed files leave stale entries in `.ironspec-registry.json`. For renamed files, the supersedes chain is broken because the old path retains its entry while the new path creates a fresh one with no `supersedes` link.
**Fix:** Add a `prune(existing_paths: set[str])` method and call it at end of `parse_gsd_project`.

### WR-07: `_unescape_xml` is dead code

**File:** `src/ironspec/parsers/_plan.py:90-101`
**Issue:** `_unescape_xml()` is defined but never called anywhere in the codebase. The docstring acknowledges that ET handles unescaping natively. This is dead code that may mislead future maintainers into thinking it is used.
**Fix:** Remove the function.

### WR-08: Roadmap emitter splits `context` by fragile `"Milestones:"` substring

**File:** `src/ironspec/emitters/_roadmap.py:26-37`
**Issue:** The parser joins overview and milestones into `spec_node.context` with `"Milestones:\n"` as a separator (gsd.py:183). The emitter splits them back out using `"Milestones:" in overview` (line 27) and `.split("Milestones:\n", 1)` (line 35). If a project's overview text legitimately contains the word "Milestones:", the split produces incorrect output. This is an undocumented in-band encoding convention between parser and emitter.
**Fix:** Store overview and milestones separately in `extensions.data` rather than encoding into a single `context` string.

## Info

### IN-01: `_ext_data` helper duplicated in 3 emitter files

**File:** `src/ironspec/emitters/gsd.py:52`, `src/ironspec/emitters/_plan.py:21`, `src/ironspec/emitters/_roadmap.py:101`
**Issue:** Identical function copied three times.
**Fix:** Extract to `ironspec/emitters/_utils.py` and import.

### IN-02: `_is_raw_import` duplicated with different implementations

**File:** `src/ironspec/emitters/gsd.py:74-79`, `src/ironspec/testing/round_trip.py:105-118`
**Issue:** Two implementations differ in defensive coding style (direct attribute access vs `getattr`). Both serve the same purpose.
**Fix:** Extract to shared utility.

### IN-03: Unused variables in `parse_gsd_project`

**File:** `src/ironspec/parsers/gsd.py:147,159,163`
**Issue:** `roadmap_raw_import` (line 147/159) and `prior` (line 163) are assigned but never read.
**Fix:** Remove or use for supersedes logic.

### IN-04: Test files hardcode developer home paths

**File:** `tests/test_gsd_roundtrip.py:663,683`
**Issue:** Gate 2 tests reference `Path.home() / "Dev/ironspec/..."` and `Path.home() / "Dev/vaults/personal/..."`. These always skip in CI. The `pytest.skip()` calls handle this gracefully, but the paths are specific to one developer.
**Fix:** Use environment variables (e.g., `IRONSPEC_TEST_SPECS`) for external test spec paths.

### IN-05: `depends_on is None` guard is unreachable

**File:** `src/ironspec/parsers/_plan.py:240-241`
**Issue:** `depends_on = fm.get("depends_on") or []` on line 240 guarantees the result is never `None` (any falsy value becomes `[]`). The subsequent `if depends_on is None: depends_on = []` on line 241 is dead code.
**Fix:** Remove the unreachable guard, or replace both lines with:
```python
raw = fm.get("depends_on")
depends_on = raw if isinstance(raw, list) else []
```

---

_Reviewed: 2026-04-16_
_Reviewer: Claude (gsd-code-reviewer)_
_Depth: deep_
