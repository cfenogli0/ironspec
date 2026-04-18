---
phase: 03-gsd-parser-emitter
fixed_at: 2026-04-16T22:30:00Z
review_path: .planning/phases/03-gsd-parser-emitter/03-REVIEW.md
iteration: 1
findings_in_scope: 11
fixed: 11
skipped: 0
status: all_fixed
---

# Phase 03: Code Review Fix Report

**Fixed at:** 2026-04-16T22:30:00Z
**Source review:** .planning/phases/03-gsd-parser-emitter/03-REVIEW.md
**Iteration:** 1

**Summary:**
- Findings in scope: 11
- Fixed: 11
- Skipped: 0

## Fixed Issues

### CR-01: XML entity expansion (billion-laughs) vector in task parser

**Files modified:** `src/ironspec/parsers/_plan.py`
**Commit:** e4894f8
**Applied fix:** Added explicit rejection of DOCTYPE declarations in task block XML before passing to ET.fromstring. Checks the raw block text for `<!DOCTYPE` (case-insensitive) and raises ET.ParseError if found, which is caught by the existing error handler. This avoids adding a new `defusedxml` dependency while providing a direct mitigation.

### CR-02: Double-checksum computes different hashes for same file

**Files modified:** `src/ironspec/parsers/_registry.py`
**Commit:** 5f8480c
**Applied fix:** Changed `create_raw_import` to read raw bytes first, then decode for content, and hash the raw bytes directly. This matches `file_checksum()` which also hashes `read_bytes()`, preventing BOM-related divergence.

### CR-03: Unguarded NoneType subscript on corrupted registry

**Files modified:** `src/ironspec/parsers/gsd.py`
**Commit:** 6339ec3
**Applied fix:** Added defensive `"node_id" in entry` checks at both registry access sites (roadmap and phase file loops). For roadmap: restructured the if/else to treat corrupt entries same as changed files. For phase files: moved `continue` inside the valid-entry branch so corrupt entries fall through to re-parse. Also changed `prior_entry["node_id"]` to `prior_entry.get("node_id")` for the supersedes link lookup.

### WR-01: emit_plan() overwrites fm["phase"] three times

**Files modified:** `src/ironspec/emitters/_plan.py`
**Commit:** 2c188b3
**Applied fix:** Removed the first two dead `fm["phase"]` assignments and associated dead `pass` statements. Replaced with a single assignment that produces the correct `{phase_num}-{slug}` format matching the parser's expected frontmatter.

### WR-02: shutil.rmtree on overwrite without safety check

**Files modified:** `src/ironspec/emitters/gsd.py`
**Commit:** f6172d4
**Applied fix:** Added a guard before `shutil.rmtree` that verifies the directory contains either a `phases/` subdirectory or a `ROADMAP.md` file. Raises `ValueError` if neither is present, preventing accidental deletion of non-.planning directories.

### WR-03: Auxiliary file name collision when multiple nodes share source_type

**Files modified:** `src/ironspec/emitters/gsd.py`
**Commit:** e0b18c6
**Applied fix:** Added per-phase `emitted_filenames` set tracking. When a filename collision is detected (same name already emitted), appends an incrementing counter suffix (e.g., `03-CONTEXT-2.md`). Applied to both context and research file emission loops.

### WR-04: parse_gsd_phase hardcodes directory depth assumption

**Files modified:** `src/ironspec/parsers/gsd.py`
**Commit:** 52bd9c2
**Applied fix:** Added optional `root: Path | None = None` parameter to `parse_gsd_phase`. When not provided, falls back to the existing 3-levels-up heuristic. Callers with non-standard nesting can now pass root explicitly.

### WR-05: round_trip_test leaks temp directories

**Files modified:** `src/ironspec/testing/round_trip.py`
**Commit:** 6cd975d
**Applied fix:** Replaced bare `tempfile.mkdtemp()` calls with `tempfile.TemporaryDirectory()` context managers. All three temp directories (work dir, two registry dirs) are now cleaned up automatically when the function returns. Removed the unused `cleanup` variable.

### WR-06: Registry never prunes deleted files

**Files modified:** `src/ironspec/parsers/_registry.py`, `src/ironspec/parsers/gsd.py`
**Commit:** f02ca7d
**Applied fix:** Added `Registry.prune(existing_paths)` method that removes entries not in the provided set. In `parse_gsd_project`, tracks all seen file paths in a `seen_paths` set and calls `registry.prune(seen_paths)` before saving.

### WR-07: _unescape_xml is dead code

**Files modified:** `src/ironspec/parsers/_plan.py`
**Commit:** 4e1c03f
**Applied fix:** Removed the `_unescape_xml` function entirely. Confirmed it was only defined (line 90) and never called anywhere in the codebase.

### WR-08: Roadmap emitter splits context by fragile "Milestones:" substring

**Files modified:** `src/ironspec/parsers/gsd.py`, `src/ironspec/emitters/_roadmap.py`
**Commit:** 90687c1
**Applied fix:** Parser now stores only the overview in `spec_node.context` and puts milestones in `extensions.data.milestones`. Emitter reads milestones from `extensions.data` via `_ext_data()` instead of splitting the context string on "Milestones:". Eliminates the fragile in-band encoding convention.

---

_Fixed: 2026-04-16T22:30:00Z_
_Fixer: Claude (gsd-code-fixer)_
_Iteration: 1_
