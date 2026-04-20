# Gate 1 -- Field Stability Log

## Summary
- Total specs: 10
- Real specs: 7 (5 GSD, 2 SpecKit from real sources)
- Synthetic: 3 (minimal-viable, missing-sections, extension-heavy)
- New field categories introduced: 0
- Last new field appeared in: none (no new field categories discovered in any spec)
- Gate 1 result: PASS

## Per-Spec Tracking

### Spec 01: gsd-acme-platform-inventory (GSD)
- Source: GSD (acme-platform Phase 1 -- Inventory)
- File: test-specs/gsd/01-acme-platform-inventory.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used:
  - `plans_count` -- GSD phase plan count, no IR equivalent
  - `phase_number` -- Phase sequence number for sorting
  - `roadmap_position` -- Contextual position in project roadmap
  - `execution_model` -- GSD execution concern (sequential/parallel)

### Spec 02: gsd-acme-platform-config (GSD)
- Source: GSD (acme-platform Phase 2 -- Config and Logging Foundation)
- File: test-specs/gsd/02-acme-platform-config.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used:
  - `plans_count` -- GSD phase plan count (2 plans)
  - `phase_number` -- Phase sequence number
  - `roadmap_position` -- Position in project roadmap
  - `config_inventory` -- Detailed config section/key inventory, implementation detail

### Spec 03: gsd-ironspec-schema (GSD)
- Source: GSD (IronSpec Phase 1 -- IR Schema & Validation Script)
- File: test-specs/gsd/03-ironspec-schema.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used:
  - `plans_count` -- GSD phase plan count (3 plans)
  - `phase_number` -- Phase sequence number
  - `roadmap_position` -- Position in project roadmap
  - `requirements` -- GSD requirement traceability IDs
  - `high_risk_items` -- GSD risk callouts per phase

### Spec 04: gsd-acme-platform-security (GSD)
- Source: GSD (acme-platform Phase 3 -- Security, Bugs, and Hardening)
- File: test-specs/gsd/04-acme-platform-security.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used:
  - `plans_count` -- GSD phase plan count (4 plans)
  - `phase_number` -- Phase sequence number
  - `roadmap_position` -- Position in project roadmap
  - `requirements` -- GSD requirement traceability IDs (13 requirements)

### Spec 05: gsd-acme-platform-tests (GSD)
- Source: GSD (acme-platform Phase 4 -- Tests and Documentation)
- File: test-specs/gsd/05-acme-platform-tests.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used:
  - `plans_count` -- GSD phase plan count (3 plans)
  - `phase_number` -- Phase sequence number
  - `roadmap_position` -- Position in project roadmap
  - `requirements` -- GSD requirement traceability IDs (6 requirements)
  - `test_frameworks` -- Test framework choices (pytest, bats)

### Spec 06: speckit-template-feature (SpecKit)
- Source: SpecKit (hypothetical template project -- spec-template)
- File: test-specs/speckit/01-spec-template.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used:
  - `has_constitution` -- Boolean flag for constitution.md presence
  - `constitution_principles_count` -- Number of principles in constitution
  - `user_stories` -- Original user story format (flattened to AC in IR)
  - `task_count` -- Task breakdown count from tasks.md
  - `task_completion_ratio` -- SpecKit task tracking metric

### Spec 07: synth-minimal-viable (Synthetic)
- Source: native (directly authored in IR format)
- File: test-specs/synthetic/minimal-viable.md
- New fields discovered: none
- Fields promoted to core: none
- Extensions used: none (minimal spec)

### Spec 08: speckit-webapp-auth (SpecKit)
- Source: SpecKit (webapp auth feature -- realistic translation)
- File: test-specs/speckit/02-speckit-feature-auth.md
- New fields discovered: []
- Fields promoted to core: none
- Extensions used:
  - `has_constitution` -- Boolean flag (appeared in spec 06)
  - `constitution_principles_count` -- Principle count (appeared in spec 06)
  - `user_stories` -- User story format (appeared in spec 06)
  - `task_count` -- Task count (appeared in spec 06)
  - `task_completion_ratio` -- Completion metric (appeared in spec 06)
- Gate 1 note: All extension fields are repeats of categories seen in spec 06. Zero new field categories.

### Spec 09: speckit-webapp-deploy (SpecKit)
- Source: SpecKit (webapp deploy feature -- realistic translation)
- File: test-specs/speckit/03-speckit-feature-deploy.md
- New fields discovered: []
- Fields promoted to core: none
- Extensions used:
  - `has_constitution` -- Boolean flag (appeared in specs 06, 08)
  - `constitution_principles_count` -- Principle count (appeared in specs 06, 08)
  - `user_stories` -- User story format (appeared in specs 06, 08)
  - `task_count` -- Task count (appeared in specs 06, 08)
  - `task_completion_ratio` -- Completion metric (appeared in specs 06, 08)
- Gate 1 note: All extension fields are repeats. Zero new field categories.

### Spec 10: speckit-webapp-api (SpecKit)
- Source: SpecKit (webapp API feature -- realistic translation)
- File: test-specs/speckit/04-speckit-feature-api.md
- New fields discovered: []
- Fields promoted to core: none
- Extensions used:
  - `has_constitution` -- Boolean flag (appeared in specs 06, 08, 09)
  - `constitution_principles_count` -- Principle count (appeared in specs 06, 08, 09)
  - `user_stories` -- User story format (appeared in specs 06, 08, 09)
  - `task_count` -- Task count (appeared in specs 06, 08, 09)
  - `task_completion_ratio` -- Completion metric (appeared in specs 06, 08, 09)
- Gate 1 note: All extension fields are repeats. Zero new field categories.

### Additional Synthetics (not counted for Gate 1 new-field tracking)

**synth-missing-sections (Synthetic)**
- File: test-specs/synthetic/missing-sections.md
- Extensions used: none (sparse document edge case)

**synth-extension-heavy (Synthetic)**
- File: test-specs/synthetic/extension-heavy.md
- Extensions used: priority_score, team_size, sprint_velocity, risk_rating, custom_tags, estimated_effort_hours, business_unit, compliance_level, review_committee (9 fields from unknown source)
- Note: These are project management/governance metadata, not spec content categories. Extension-heavy is a stress test, not a real translation.

## Extension Frequency Analysis

Extension fields appearing across multiple specs:

| Extension Field | Spec Count | Percentage | Category |
|-----------------|-----------|------------|----------|
| plans_count | 5/10 | 50% | GSD execution metadata |
| phase_number | 5/10 | 50% | GSD execution metadata |
| roadmap_position | 5/10 | 50% | GSD execution metadata |
| has_constitution | 4/10 | 40% | SpecKit constitution tracking |
| constitution_principles_count | 4/10 | 40% | SpecKit constitution tracking |
| user_stories | 4/10 | 40% | SpecKit user story format |
| task_count | 4/10 | 40% | SpecKit task tracking |
| task_completion_ratio | 4/10 | 40% | SpecKit task tracking |
| requirements | 3/10 | 30% | GSD requirement traceability |

### Promotion/Rejection Rationale

**plans_count (50%), phase_number (50%), roadmap_position (50%) -- REJECT (keep as extension)**
These are GSD-specific execution metadata. They only appear in GSD specs (5/5 GSD specs have them, 0/5 non-GSD specs). Promoting them would add tool-specific fields to the core schema, violating Design Principle 2. They are properly placed in `extensions.gsd`.

**has_constitution (40%), constitution_principles_count (40%) -- REJECT (keep as extension)**
These are SpecKit-specific constitution metadata. They only appear in SpecKit specs (4/4 SpecKit specs have them). The IR already has `governed_by` as the core field for constitution relationships. These extension fields provide additional detail beyond what `governed_by` captures. Promoting them would duplicate the constitution tracking already handled by `governed_by` and `type: constitution`.

**user_stories (40%) -- REJECT (keep as extension)**
User stories are a SpecKit presentation format for requirements. The IR captures the content in `acceptance_criteria`; the original format is preserved in extensions for round-trip fidelity. Promoting user_stories would add a format-specific field to a format-agnostic schema.

**task_count (40%), task_completion_ratio (40%) -- REJECT (keep as extension)**
These are execution tracking metrics. The IR captures spec status in the `status` field; granular task tracking is an execution concern with no spec-level equivalent.

**requirements (30%) -- REJECT (keep as extension)**
Requirement traceability is a GSD process concern. The IR `id` field connects specs to other systems; requirement IDs are one of many possible external reference types. Promoting this would create a GSD-specific field in the core schema.

## Known Loss Surface — GSD Granularity

### The Problem

The current IR design (PARS-01: "one IR node per phase") produces one flat spec per GSD phase. A GSD phase is a multi-layered artifact:

| GSD Artifact | Typical Lines | Content | IR Fate |
|---|---|---|---|
| ROADMAP.md entry | 15-30 | Goal, success criteria, dependencies, requirement IDs | **Captured** (goal, acceptance_criteria, depends_on) |
| CONTEXT.md | 80-150 | User design decisions (D-01 through D-N), locked choices | **Lost** |
| N × PLAN.md | 150-400 each | Task-level actions, acceptance criteria, read_first, TDD flags, wave/parallel structure, key_links, interface contracts, must_haves | **Lost** |
| RESEARCH.md | 300-600 | Technical investigation, patterns, pitfalls, stack analysis, architecture recommendations | **Lost** |
| VALIDATION.md | 60-100 | Test infrastructure, per-task verification map, sampling rates | **Lost** |
| VERIFICATION.md | 100-200 | Must-have truths, gap analysis, human verification items | **Lost** |
| N × SUMMARY.md | 50-100 each | Execution results, deviations, self-checks | **Lost** |

**Quantified example:** acme-platform Phase 3 (Security) = 2,170 lines across 8 files. IR translation = 142 lines. **93% content loss.**

### What Survives vs What's Discarded

**Survives (phase-level):**
- Goal statement
- Success criteria → acceptance_criteria
- Dependencies between phases
- Basic scope (in_scope, out_of_scope, constraints — all inferred from prose, not direct extracts)
- Status, source_tool, type

**Discarded (plan/task-level):**
- Individual plan objectives and decomposition strategy
- Task-level actions with concrete values (the "how")
- Task-level acceptance criteria (grep-verifiable conditions)
- read_first dependency chains
- TDD methodology flags and red/green phase structure
- Wave structure and parallelization decisions
- Key links and interface contracts between plans
- Design decisions from CONTEXT.md (locked choices the user made)
- Research findings, pitfall analysis, stack recommendations
- Requirement ID traceability (pushed to extensions, not structured)
- Execution results and deviation logs

### Why This Matters

The core value of IronSpec is "same-tool round-trip fidelity with zero silent loss." A `GSD → IR → GSD` round-trip from the current one-node-per-phase model would produce a single flat spec that bears no resemblance to the original multi-plan structure. The round-trip is not just lossy — it's destructively lossy. The IR cannot reconstruct anything close to the original.

### `source_file` Is Misleading

Current GSD specs set `source_file` to a single PLAN.md (e.g., `03-01-PLAN.md`), but the translation actually drew from the ROADMAP entry, multiple plans, and context files. The field should reference the phase directory, not a single file.

### Decision: Investigate Plan-Level IR Nodes (Phase 2)

**Decided 2026-03-27 during Gate 1 human review.**

The goal is near-lossless, algorithmic/deterministic translation. One node per phase cannot achieve this. Phase 2 research should investigate a hierarchical node model:

- **Phase node** (`type: phase`): Goal, success criteria, dependencies — what exists today
- **Plan node** (`type: plan`): Objective, tasks, wave, depends_on, files_modified — one per PLAN.md
- **Task node** (`type: task`): Action, acceptance criteria, read_first, TDD flag — one per task within a plan
- **Context node** (`type: context`): Design decisions — one per CONTEXT.md
- **Research node** (`type: research`): Technical findings — one per RESEARCH.md

The `derived_from` and `depends_on` edges would wire these into a DAG that mirrors the original GSD structure. The parser would be deterministic (structural extraction, not interpretation), and round-trip fidelity could approach lossless for the structured fields.

This is a schema expansion decision, not a field-level change. The current 27-field schema is stable for *what it covers* — the instability is in the granularity model, not the field set.

## Gate 1 Verdict

- [x] Zero new field categories in specs 8, 9, 10
- [x] Every dropped field has written justification (see Translation Notes in each spec)
- [x] Every promoted field appeared in at least 3 of 10 specs (N/A -- no fields promoted; all >30% candidates explicitly rejected with rationale above)
- [x] Known loss surface documented (see above — GSD granularity is the dominant loss, not field gaps)

**Gate 1: PASS (qualified)**

The IR schema field set (27 fields at version 0.1.0) is stable across 10 manually translated specs. No new field categories emerged in the final 3 specs. Extension threshold candidates reviewed and rejected with rationale.

**Qualification:** The field set is stable, but the granularity model (one node per phase) produces destructive loss for GSD sources. Phase 2 must investigate hierarchical node types (phase → plan → task) to achieve the project's near-lossless translation goal. The `type` enum will likely expand beyond `spec | constitution` to include `phase`, `plan`, `task`, `context`, `research`. This is a schema architecture change, not a field instability — Gate 1's field stability criterion is met.

The schema is ready for Phase 2 Pydantic models, with the understanding that the model will need to support multiple node types beyond spec/constitution.
