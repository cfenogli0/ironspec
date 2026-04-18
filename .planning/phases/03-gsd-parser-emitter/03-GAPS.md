---
phase: 03-gsd-parser-emitter
type: gap-analysis
created: 2026-04-17
status: confirmed
---

# Phase 03 Gap Analysis

Executed against the live codebase at ~/Dev/ironspec/ironspec on 2026-04-17.

## Summary

Round-trip Gate 2 **actually fails** with 31 unexplained diffs. The existing Gate 2
tests pass only because the threshold is `field_diffs <= node_count_original` (allows
up to 1 unexplained diff per node). Additionally, Phases 1-2 test suites and the CLI
validate command were never rebuilt when the workspace agents reconstructed the codebase.

49 tests pass. Round-trip report: 58 original nodes, 51 round-tripped, 31 unexplained diffs.

## Bug 1: XML parser fails on unescaped angle brackets (15/18 tasks malformed)

**Root cause:** Real PLAN.md files contain `>` and `<` in behavior text (e.g.,
`50% > 30%`, `25% < 30%`). `xml.etree.ElementTree.fromstring()` rejects these as
invalid tokens. The parser falls back to "Malformed Task N" with `parse_error=True`.

**Impact:** 15 of 18 task nodes have no goal, no description, no acceptance_criteria --
only a raw dump in extensions. The parser extracts almost nothing from real plans.

**Fix:** Pre-process task block content to escape bare `<` and `>` that are not part of
XML tags before passing to ElementTree. Or switch to a more lenient extraction approach
(regex for known child elements rather than full XML parse).

**Files:** `src/ironspec/parsers/_plan.py` (extract_tasks function)

## Bug 2: SUMMARY file aggregation (11 missing + 4 extra nodes)

**Root cause:** Parser creates per-plan SUMMARY nodes (e.g., `context-01-01-01-SUMMARY`,
`context-01-01-02-SUMMARY`, `context-01-01-03-SUMMARY` for phase 01's three plan
summaries). Emitter writes all three to the same file `01-SUMMARY.md`, overwriting
each time (last write wins). Re-parse creates one node `context-01-01-SUMMARY` instead
of three.

**Impact:** 11 missing nodes + 4 extra nodes = 15 node-level diffs.

**Fix:** Emitter must preserve per-plan SUMMARY filenames. If source was `01-01-SUMMARY.md`,
emit to `01-01-SUMMARY.md`, not `01-SUMMARY.md`. The source_type metadata already
distinguishes per-plan vs per-phase summaries.

**Files:** `src/ironspec/emitters/gsd.py` (auxiliary file routing)

## Bug 3: Task goal leakage on re-parse of malformed tasks

**Root cause:** When emitter writes a malformed task (one with `parse_error=True`), it
emits the title as a `<name>` element. On re-parse, the task name gets copied into both
`title` and `goal` fields. First parse: `goal=""`. Second parse: `goal="Malformed Task 1"`.

**Impact:** 15 task-level field diffs (every malformed task).

**Fix:** Downstream of Bug 1. Fixing the XML parser to handle real content eliminates most
malformed tasks. For genuinely malformed tasks, the emitter should not emit them with
synthetic names, or the parser should preserve `goal=""` when re-parsing a task that was
emitted from a malformed source.

## Bug 4: REVIEW.md not round-tripped

**Root cause:** Parser creates a ContextNode for `03-REVIEW.md` with `source_type="other"`.
Emitter doesn't recognize "other" as a known auxiliary type and drops it (or writes it to
a generic path the re-parser doesn't find).

**Impact:** 1 missing node.

**Fix:** Emitter should handle REVIEW source_type, or use a generic fallback that preserves
the original filename.

**Files:** `src/ironspec/emitters/gsd.py`

## Bug 5: SpecNode acceptance_criteria diff

**Root cause:** Not fully traced but likely a serialization issue where AcceptanceCriterion
objects compare differently after round-trip (e.g., field ordering or whitespace in
description text).

**Impact:** 1 field-level diff on the SpecNode.

## Bug 6: Gate 2 threshold is meaningless

**Root cause:** `_assert_gate2` allows `len(field_diffs) <= report.node_count_original`.
For a 58-node project, that's 58 unexplained field diffs allowed. This is not a gate.

**Fix:** Gate 2 should require `report.passed == True` (zero unexplained diffs) after all
bugs are fixed.

## Missing Phase 1-2 Deliverables

These were never rebuilt when the workspace agents reconstructed the codebase:

| Missing | Phase | Summary Reference |
|---------|-------|-------------------|
| `tests/test_models.py` (34 tests) | 02-01 | Model validation, cross-field validators, enum values |
| `tests/test_io.py` (15 tests) | 02-02 | Frontmatter round-trip, edge cases |
| `tests/test_cli.py` (15 tests) | 02-03 | CLI validate command, exit codes |
| `tests/test_schema_fields.py` (8 tests) | 01-01 | SCHEMA_FIELDS dict validation |
| `tests/test_validate_coverage.py` (16 tests) | 01-02 | Coverage script |
| `tests/test_no_llm_deps.py` (2 tests) | 02-01 | No LLM imports guard |
| `src/ironspec/cli/main.py` | 02-03 | validate_document + CLI wiring |
| `scripts/validate_coverage.py` (645 lines) | 01-02 | Coverage analysis script |

## Priority Order

1. **Bug 1** (XML parser) -- fixes 15/18 malformed tasks, unblocks Gate 2
2. **Bug 2** (SUMMARY aggregation) -- fixes 15 node-level diffs
3. **Bug 3** (goal leakage) -- mostly resolved by Bug 1 fix
4. **Bug 4** (REVIEW.md) -- fixes 1 node diff
5. **Bug 5** (acceptance_criteria) -- fixes 1 field diff
6. **Bug 6** (Gate 2 threshold) -- tighten after bugs fixed
7. **Missing tests** (test_models, test_io) -- validates rebuilt infrastructure
8. **CLI validate** -- restores VALD-01, INFR-02
9. **Coverage script** -- lower priority dev tool

---
*Analysis: 2026-04-17*
