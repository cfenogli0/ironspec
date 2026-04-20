---
id: gsd-acme-platform-inventory-001
title: Acme Platform Inventory
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: Every component of the system is classified and a rollback-safe baseline exists before any file is changed
context: >-
  Acme Platform is a personal agent-driven operating system built on Claude Code.
  Before any tech debt cleanup or hardening work can begin, a comprehensive
  inventory of all commands, agents, scripts, and config files must exist
  with cross-reference maps and classification decisions.
acceptance_criteria:
  - description: >-
      A classification list exists for every command, agent, script, and config
      file with a keep/fix/consolidate/remove/promote decision and a one-line
      justification
    verifiable: true
    verification_method: manual QA
  - description: >-
      All dead code and orphaned config are identified by name
    verifiable: true
    verification_method: code review
  - description: >-
      All overlapping commands and agents are identified with the better
      implementation called out
    verifiable: true
    verification_method: code review
  - description: >-
      Agent markdown files have been grepped for references to any script on
      the remove list with no unresolved references remaining
    verifiable: true
    verification_method: integration test
in_scope:
  - Every file under acme-platform/ directory
  - Cross-reference mapping between agents, commands, scripts, and config
  - Env var tracing from .env files to usage sites
  - Cron job reference capture
  - Natural language reference flagging in agent markdown
out_of_scope:
  - Deletion of any files (inventory only)
  - Config format changes
  - Script modifications
constraints:
  - Must read every file individually, not infer from filenames
  - Classification decisions are advisory until Phase 3 acts on them
depends_on: []
related: []
status: done
source_tool: gsd
source_file: .planning/phases/01-inventory/01-01-PLAN.md
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: the-calibrator
extensions:
  tool: gsd
  data:
    plans_count: 2
    phase_number: 1
    roadmap_position: "Phase 1 of 4"
    execution_model: sequential
---

## Summary

Phase 1 of the Acme Platform tech debt cleanup project. Audited the entire codebase
(~40 files across agents, commands, scripts, config, and supporting directories)
to build a complete cross-reference map and classification inventory.

Two plans executed: (1) Build the reference map by reading every file and running
grep-based scans, (2) Classify all components with keep/fix/consolidate/remove/promote
decisions.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from project slug + phase name + sequence
- `title`: Directly from ROADMAP.md phase heading
- `goal`: Directly from ROADMAP.md Success Criteria preamble
- `acceptance_criteria`: Each success criterion mapped to one AC entry
- `status`: Phase marked complete in ROADMAP.md (done)
- `source_tool`: GSD (hardcoded)
- `type`: spec (feature/requirement specification)

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from ROADMAP.md overview and phase description; not a direct extract
- `in_scope`: Inferred from PLAN.md task descriptions; GSD does not have an explicit in_scope section
- `out_of_scope`: Inferred from plan constraints and classification decision rules
- `constraints`: Extracted from plan task instructions; GSD constraints are embedded in task prose, not structured

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 validation has been run
- `blocked_by`: Not applicable (status is done, not blocked)
- `emit_targets`: No emitter has produced output from this spec
- `parse_warnings`: Manual translation, no parser involved
- `emit_warnings`: No emitter has produced output from this spec
- `supersedes`: This is an original spec, does not replace another

### Extensions (with justification)
- `extensions.gsd.plans_count`: GSD phases contain multiple plans; this count (2) is not captured by any IR field. Useful for understanding granularity.
- `extensions.gsd.phase_number`: GSD phases are numbered sequentially; the IR `id` captures this but the raw number is convenient for sorting.
- `extensions.gsd.roadmap_position`: Contextual position within the broader project roadmap. Helps understand relative priority.
- `extensions.gsd.execution_model`: GSD plans can be sequential or parallel; this is an execution concern with no IR equivalent.

### New field categories discovered
- None. All source fields mapped to existing IR fields or documented extensions.
