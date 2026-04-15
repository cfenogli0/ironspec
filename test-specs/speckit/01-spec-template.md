---
id: speckit-template-feature-001
title: SpecKit Spec Template Feature
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: A template-based specification workflow exists that guides users from problem statement through acceptance criteria to implementation tasks
context: >-
  SpecKit provides a structured specification workflow for software projects.
  The template system defines how specifications are written, validated, and
  tracked. This IR document represents a hypothetical feature specification
  created using the SpecKit template structure, translated to demonstrate
  SpecKit-to-IR field mapping patterns.
acceptance_criteria:
  - description: >-
      Specification document captures feature goal, user stories, and
      measurable acceptance criteria
    verifiable: true
    verification_method: manual QA
  - description: >-
      Technical plan documents stack choices, architecture constraints, and
      implementation approach
    verifiable: true
    verification_method: code review
  - description: >-
      Task breakdown is ordered with dependency markers and effort estimates
    verifiable: true
    verification_method: manual QA
  - description: >-
      Constitution principles are referenced and followed throughout
      implementation
    verifiable: false
    verification_method: null
in_scope:
  - Specification template structure and required sections
  - Technical plan integration with specification
  - Task breakdown with dependency tracking
  - Constitution governance of specification
out_of_scope:
  - Automated spec generation
  - Template customization framework
  - Multi-project specification coordination
constraints:
  - "Library-First: features must begin as standalone libraries before integration"
  - "TDD: tests written before implementation code"
  - "No external dependencies without explicit justification"
  - "Documentation ships with code, not after"
depends_on: []
related: []
governed_by:
  - const-speckit-project-001
status: draft
source_tool: speckit
source_file: .specify/specification.md
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: null
parse_warnings:
  - field: constraints
    severity: warn
    message: "Constraints populated from SpecKit constitution; constitution is richer than constraints field captures"
    source_excerpt: null
  - field: acceptance_criteria
    severity: info
    message: "User story format detected and flattened to description strings"
    source_excerpt: null
extensions:
  tool: speckit
  data:
    has_constitution: true
    constitution_principles_count: 4
    user_stories:
      - "As a developer, I want a structured specification template so that I can capture requirements consistently"
      - "As a reviewer, I want measurable acceptance criteria so that I can verify completeness objectively"
    task_count: 8
    task_completion_ratio: "0/8"
---

## Summary

A SpecKit specification translated to IR format. The source follows the standard
SpecKit `.specify/` directory structure with constitution.md, specification.md,
technical-plan.md, and tasks.md files.

The constitution principles map to the `constraints` field with documented loss
(the constitution's section headings, rationale paragraphs, and hierarchical
principle structure are flattened to constraint strings). The `governed_by` field
references the constitution node, establishing the DAG edge.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from source tool + project slug + feature number
- `title`: From specification.md feature heading
- `goal`: From specification.md feature description first paragraph
- `acceptance_criteria`: From specification.md acceptance criteria section (checklist items)
- `status`: draft (tasks show 0/8 complete)
- `source_tool`: speckit (hardcoded)
- `type`: spec (feature specification)
- `governed_by`: References constitution node ID (SpecKit projects with constitution.md get this edge)

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from specification.md background section; not always present in SpecKit specs
- `in_scope`: From specification.md "In Scope" section when present; not all SpecKit specs have this
- `out_of_scope`: From specification.md "Out of Scope" section; higher confidence because SpecKit templates include this section
- `constraints`: Constitution principles flattened to strings with section-heading prefix. This is the primary loss point for SpecKit->IR translation. The constitution has richer structure (sections, rationale, hierarchy) that is not captured in flat constraint strings.

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 run
- `blocked_by`: Not blocked
- `emit_targets`: No emitter run
- `supersedes`: Original spec
- `author`: Not captured in SpecKit template

### Extensions (with justification)
- `extensions.speckit.has_constitution`: Boolean flag for whether source project had a constitution.md. Useful for Phase 2 constitution fidelity analysis.
- `extensions.speckit.constitution_principles_count`: Number of principles in the constitution. Quick metric for constitution complexity without needing to read the constitution node.
- `extensions.speckit.user_stories`: SpecKit specifications often use "As a..." user story format. These are flattened to acceptance criteria descriptions in the IR but the original format is preserved here for fidelity analysis.
- `extensions.speckit.task_count`: Number of tasks in tasks.md. No IR equivalent (tasks are more granular than acceptance criteria).
- `extensions.speckit.task_completion_ratio`: SpecKit task completion tracking. Status is derived from this but the raw ratio provides more detail.

### New field categories discovered
- None. User stories, task tracking, and constitution metadata are SpecKit execution concerns that map to extensions. The `governed_by` field successfully captures the constitution relationship edge.

### Constitution Mapping Observations
- **Constitution principles -> constraints[]**: 4 principles mapped to 4 constraint strings with section-heading prefix
- **Information preserved**: Principle text, section grouping (via prefix)
- **Information lost**: Rationale paragraphs under each principle, hierarchical structure within sections, relative importance/priority of principles
- **governed_by wiring**: speckit-template-feature-001 -> const-speckit-project-001 (clean, simple edge)
- **Assessment**: Constitution-as-node preserves the relationship and allows querying "which specs are governed by this constitution." Constraint flattening loses the connection entirely. The edge adds value for SpecKit sources. GSD sources would not naturally have this edge.
