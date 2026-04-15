---
id: synth-minimal-001
title: Minimal Viable Spec
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: A spec with only required fields validates successfully against the IR schema
acceptance_criteria:
  - description: Schema validation passes with only required fields populated
    verifiable: true
status: draft
source_tool: native
---

Minimal viable spec for schema validation testing.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- All 9 required fields populated: id, title, version, schema_version, type, goal, acceptance_criteria, status, source_tool
- No interpretation needed; values are synthetic/direct

### Fields that required interpretation (medium confidence)
- None. All values are deliberately minimal and unambiguous.

### Fields that could not be populated (unmapped)
- All optional and recommended fields intentionally omitted to test minimum viable document
- context, in_scope, out_of_scope, constraints: omitted (recommended but not required)
- depends_on, related, governed_by, supersedes: omitted (optional relationships)
- derived_from, source_file, imported_at: omitted (not a parsed document; source_tool=native)
- last_validated, author, emit_targets, parse_warnings, emit_warnings, extensions: omitted (optional)
- blocked_by: omitted (status is not blocked)

### Extensions (with justification)
- None. This is a minimal spec with no tool-specific data.

### New field categories discovered
- None. This spec confirms the schema works with minimum data (per D-12).
