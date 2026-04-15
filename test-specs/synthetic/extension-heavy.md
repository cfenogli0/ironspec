---
id: synth-extension-heavy-001
title: Extension-Heavy Edge Case
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: A document with many extension fields triggers threshold detection and exercises extension tracking at scale
context: >-
  Synthetic spec designed to test the validation script's extension threshold
  detection (VALD-03) with a high number of unusual extension fields from an
  unknown source tool. This represents the worst case for extension tracking
  where a source tool has many fields with no IR equivalent.
acceptance_criteria:
  - description: >-
      Validation script detects and reports all extension fields with their
      frequency counts
    verifiable: true
    verification_method: unit test
  - description: >-
      Extension fields crossing the 30 percent threshold are flagged as
      promotion candidates with recommendation
    verifiable: true
    verification_method: unit test
in_scope:
  - Extension threshold detection testing
  - Extension field frequency counting
out_of_scope:
  - Real feature implementation
  - Production use
constraints:
  - This is a synthetic test fixture not a real specification
status: draft
source_tool: unknown
source_file: null
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: null
extensions:
  tool: unknown
  data:
    priority_score: 8.5
    team_size: 4
    sprint_velocity: 21
    risk_rating: high
    custom_tags:
      - platform
      - infra
    estimated_effort_hours: 120
    business_unit: platform-engineering
    compliance_level: soc2
    review_committee:
      - architect
      - security-lead
      - product-owner
---

## Summary

A synthetic spec loaded with 9 extension fields from an "unknown" source tool.
This is designed to exercise the validation script's extension threshold
detection (VALD-03) and to verify that specs with many extensions are handled
gracefully.

The extension fields represent plausible project management and governance
metadata that some spec tools might capture but that have no IR equivalent:
priority scoring, team metadata, sprint metrics, compliance classifications,
and review committee assignments.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Synthetic, directly authored
- `title`: Synthetic, directly authored
- `goal`: Describes the testing purpose
- `acceptance_criteria`: Two criteria for what this fixture tests
- `status`: draft (synthetic fixture)
- `source_tool`: unknown (simulates an unrecognized source tool)
- `type`: spec

### Fields that required interpretation (medium confidence)
- `context`: Describes the testing context; not from a real source
- `in_scope`: Test scope boundaries
- `out_of_scope`: Clarifies this is not a real spec
- `constraints`: Single constraint about synthetic nature

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 run
- `blocked_by`: Not blocked
- `emit_targets`: No emitter run
- `supersedes`: Original fixture
- `governed_by`: No constitution (unknown source tool)

### Extensions (with justification)
- `extensions.unknown.priority_score`: Numeric priority ranking (8.5/10); no IR field for priority. Some project management tools track this.
- `extensions.unknown.team_size`: Number of team members assigned; IR does not model team allocation.
- `extensions.unknown.sprint_velocity`: Agile velocity metric; execution concern with no spec-level IR equivalent.
- `extensions.unknown.risk_rating`: Risk classification (high/medium/low); IR has no risk field. Similar to GSD high_risk_items extension.
- `extensions.unknown.custom_tags`: Free-form tagging; IR does not have a tags field (tags are an Obsidian/vault concern, not a spec concern).
- `extensions.unknown.estimated_effort_hours`: Effort estimate; execution/planning concern with no IR equivalent.
- `extensions.unknown.business_unit`: Organizational assignment; IR does not model org structure.
- `extensions.unknown.compliance_level`: Compliance classification; IR models constraints but not compliance tiers.
- `extensions.unknown.review_committee`: Required reviewers; governance concern that could relate to constitution but is more operational.

### New field categories discovered
- None. All 9 extension fields are project management, governance, or execution metadata. None represent spec content that the IR should model as core fields. The IR deliberately excludes execution and organizational concerns per Design Principle 2 ("No tool-specific concepts in core").
