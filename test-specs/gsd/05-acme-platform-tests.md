---
id: gsd-acme-platform-tests-001
title: Acme Platform Tests and Documentation
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: Critical logic has test coverage and the system is documented well enough that any component can be understood without reading source
context: >-
  After Phase 3 stabilized the codebase through security fixes and bug
  resolution, the system needs test coverage over its now-stable code and
  documentation that captures the final architecture. Tests focus on token
  refresh logic, vault boundary enforcement, and bootstrap idempotency.
  Documentation includes a command reference README, plugin convention docs,
  and promotion proposals for components that outgrew their current form.
acceptance_criteria:
  - description: >-
      Running pytest tests/ passes with token refresh tests verifying expired
      token triggers refresh, refresh success updates token file, and refresh
      failure raises not swallows
    verifiable: true
    verification_method: unit test
  - description: >-
      Running bats tests/shell/ passes with vault boundary tests verifying safe
      paths pass and substring-trap paths are blocked and bootstrap idempotency
      across two runs
    verifiable: true
    verification_method: integration test
  - description: >-
      The README at acme-platform/ root lists every command with what it does what
      it reads and writes and which agent it invokes with no command undocumented
    verifiable: true
    verification_method: manual QA
  - description: >-
      A drop-in convention document explains how to add a new agent script or
      integration by placing files in the correct directories with no plumbing
      edits required
    verifiable: true
    verification_method: manual QA
  - description: >-
      Promotion proposals exist for every candidate that has outgrown its
      current form with what it does why promote proposed interface tier and
      dependencies
    verifiable: true
    verification_method: code review
in_scope:
  - Pytest tests for token refresh logic (gcal_sync, oura_sync)
  - Pytest tests for doctor diagnostic checks
  - Pytest tests for AppleScript JSON parsing
  - Bats tests for vault boundary enforcement
  - Bats tests for bootstrap idempotency
  - README command reference
  - Plugin convention documentation
  - Promotion proposals for mature components
out_of_scope:
  - Test coverage for agent markdown behavior (not testable programmatically)
  - Performance testing or benchmarking
  - CI/CD pipeline setup
  - Test fixtures from production data (use sanitized fixtures)
constraints:
  - Tests written against stable code only (Phase 3 must be complete)
  - Pytest for Python tests, Bats for shell tests
  - Test fixtures use sanitized real API responses, never production secrets
  - Documentation must be accurate against current codebase state
depends_on:
  - gsd-acme-platform-security-001
related:
  - gsd-acme-platform-inventory-001
  - gsd-acme-platform-config-001
status: draft
source_tool: gsd
source_file: .planning/phases/04-tests-and-documentation/04-01-PLAN.md
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: the-calibrator
extensions:
  tool: gsd
  data:
    plans_count: 3
    phase_number: 4
    roadmap_position: "Phase 4 of 4"
    requirements:
      - TEST-01
      - TEST-02
      - TEST-03
      - DOCS-01
      - DOCS-02
      - DOCS-03
    test_frameworks:
      - pytest
      - bats
---

## Summary

Phase 4 (final phase) of the Acme Platform tech debt cleanup project. Tests are
written after all code changes are complete (Phases 1-3), ensuring test targets
are stable. Documentation captures the final state of the system for future
maintainers.

Three plans: (1) Python tests for token refresh and script logic, (2) Shell
tests for vault boundary and bootstrap, (3) Documentation including README,
plugin conventions, and promotion proposals.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from project slug + phase name + sequence
- `title`: Directly from ROADMAP.md phase heading
- `goal`: Directly from ROADMAP.md phase goal statement
- `acceptance_criteria`: Each success criterion (5) mapped to one AC entry
- `status`: Phase not started (draft, depends on Phase 3 completion)
- `source_tool`: GSD (hardcoded)
- `type`: spec (feature/requirement specification)
- `depends_on`: Phase 4 depends on Phase 3 (security hardening)
- `related`: Cross-references to earlier phases that produced the code being tested

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from ROADMAP overview and phase rationale; Phase 4 context depends on understanding the full project arc
- `in_scope`: Aggregated from all three PLAN.md task lists; more granular than GSD phase-level description
- `out_of_scope`: Explicitly stated boundaries; clearer than prior phases because testing scope is naturally well-bounded
- `constraints`: Extracted from plan instructions and testing philosophy; GSD embeds these in task prose

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 validation run
- `blocked_by`: Not blocked (status is draft, but depends_on captures the ordering)
- `emit_targets`: No emitter run
- `parse_warnings`: Manual translation
- `emit_warnings`: No emitter run
- `supersedes`: Original spec
- `governed_by`: GSD does not have a constitution concept

### Extensions (with justification)
- `extensions.gsd.plans_count`: 3 plans in this phase
- `extensions.gsd.phase_number`: Phase sequence number for sorting
- `extensions.gsd.roadmap_position`: Position in broader project roadmap (Phase 4 of 4, final phase)
- `extensions.gsd.requirements`: 6 requirement IDs mapped to this phase
- `extensions.gsd.test_frameworks`: Test framework choices are GSD execution detail with no IR equivalent

### New field categories discovered
- None. Test framework metadata and requirement traceability remain execution concerns in extensions.
