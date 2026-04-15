---
id: synth-missing-sections-001
title: Sparse Document Edge Case
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: A document with all recommended and optional fields absent validates gracefully and reports accurate unmapped counts
acceptance_criteria:
  - description: >-
      Validation script classifies all absent recommended fields as unmapped
      with appropriate notes
    verifiable: true
    verification_method: unit test
  - description: >-
      No required field violations exist because all required fields are
      populated
    verifiable: true
    verification_method: unit test
status: draft
source_tool: native
---

## Summary

A synthetic spec designed to test graceful handling of sparse documents. All
recommended fields (context, in_scope, out_of_scope, constraints) are
intentionally absent. All optional fields are intentionally absent. Only the
9 required fields are populated (id, title, version, schema_version, type,
goal, acceptance_criteria, status, source_tool).

This exercises the validation script's ability to report accurate unmapped
counts without treating missing optional/recommended fields as errors.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- All 9 required fields populated: id, title, version, schema_version, type, goal, acceptance_criteria, status, source_tool
- No interpretation needed; values are synthetic/direct

### Fields that required interpretation (medium confidence)
- None. All values are deliberately minimal.

### Fields that could not be populated (unmapped)
- context: intentionally omitted (recommended)
- in_scope: intentionally omitted (recommended)
- out_of_scope: intentionally omitted (recommended)
- constraints: intentionally omitted (recommended)
- depends_on, related, governed_by, supersedes: intentionally omitted (optional relationships)
- derived_from, source_file, imported_at: omitted (source_tool=native, not parsed)
- last_validated, author, emit_targets, parse_warnings, emit_warnings, extensions: omitted (optional)
- blocked_by: omitted (status is not blocked)

### Extensions (with justification)
- None. This spec intentionally has no tool-specific data.

### New field categories discovered
- None. This spec confirms graceful handling of sparse documents (per D-12).
