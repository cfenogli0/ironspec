---
id: gsd-acme-platform-security-001
title: Acme Platform Security Bugs and Hardening
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: All known security gaps are closed, all known bugs are fixed, and the integration scripts and bootstrap are reliable on a new machine
context: >-
  Acme Platform cron-driven sync scripts (gcal_sync.py, oura_sync.py) had bare
  except clauses hiding real errors, token files written without restrictive
  permissions, a unit-conversion bug in token expiry computation, and a
  hardcoded timezone. Bootstrap lacked pre-flight validation for missing vault
  paths and required env vars. This phase fixes all known security and
  reliability issues using the config and logging foundation from Phase 2.
acceptance_criteria:
  - description: >-
      Token files written by gcal_sync.py and apple_cal_sync.py have 0o600
      permissions verifiable with ls -la
    verifiable: true
    verification_method: integration test
  - description: >-
      A git commit that includes a file under data/health/ or data/calendar/
      is blocked by the pre-commit hook with a clear rejection message
    verifiable: true
    verification_method: integration test
  - description: >-
      Calendar sync never silently drops events with pipe characters in their
      titles because AppleScript outputs structured JSON not pipe-delimited text
    verifiable: true
    verification_method: integration test
  - description: >-
      Running bootstrap on a machine with a missing vault directory or missing
      required env var produces a clear actionable failure message before any
      other work proceeds
    verifiable: true
    verification_method: manual QA
  - description: >-
      Full machine bootstrap completes under 30 minutes and is idempotent
      running it twice produces the same result without errors
    verifiable: true
    verification_method: integration test
  - description: >-
      Session-start surfaces a warning to stdout when vault path is missing or
      context files are malformed instead of continuing silently
    verifiable: true
    verification_method: manual QA
in_scope:
  - Token file permission hardening (gcal_sync, oura_sync, apple_cal_sync)
  - Pre-commit hook for health/calendar data directory protection
  - AppleScript output refactor from pipe-delimited to structured JSON
  - Bootstrap pre-flight validation (vault paths, env vars, idempotency)
  - Session-start error surfacing for vault and context issues
  - Bare except replacement with specific exception types
  - Token expiry units bug fix (seconds vs milliseconds)
  - Hardcoded timezone removal
out_of_scope:
  - New feature development
  - Script logic changes beyond security and bug fixes
  - Changing the secrets management approach
  - External dependency additions
constraints:
  - Must use Phase 2 config module for timezone and other config values
  - Token permission enforcement must be 0o600 (owner read/write only)
  - Pre-commit hook must not block non-data commits
  - Bootstrap must complete under 30 minutes including all prerequisites
depends_on:
  - gsd-acme-platform-config-001
related:
  - gsd-acme-platform-inventory-001
status: draft
source_tool: gsd
source_file: .planning/phases/03-security-bugs-and-hardening/03-01-PLAN.md
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: the-calibrator
extensions:
  tool: gsd
  data:
    plans_count: 4
    phase_number: 3
    roadmap_position: "Phase 3 of 4"
    requirements:
      - BUGF-01
      - BUGF-02
      - BUGF-03
      - BUGF-04
      - SECR-01
      - SECR-02
      - SECR-03
      - SECR-04
      - OBSV-03
      - OBSV-04
      - BOOT-01
      - BOOT-02
      - BOOT-03
---

## Summary

Phase 3 of the Acme Platform tech debt cleanup project. This is the largest phase
with 4 plans covering security hardening, bug fixes, AppleScript refactoring,
and bootstrap reliability. All fixes depend on the config and logging foundation
established in Phase 2.

The phase addresses 13 requirements across four categories: bug fixes (BUGF),
security (SECR), observability (OBSV), and bootstrap (BOOT).

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from project slug + phase name + sequence
- `title`: Directly from ROADMAP.md phase heading
- `goal`: Directly from ROADMAP.md phase goal statement
- `acceptance_criteria`: Each success criterion (6) mapped to one AC entry
- `status`: Phase not started (draft)
- `source_tool`: GSD (hardcoded)
- `type`: spec (feature/requirement specification)
- `depends_on`: Phase 3 depends on Phase 2 (config foundation)

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from ROADMAP overview, CONTEXT.md, and plan objectives; combined four plan descriptions into a single context paragraph
- `in_scope`: Aggregated from all four PLAN.md files' task lists; GSD distributes scope across plans
- `out_of_scope`: Inferred from project constraints and phase boundaries; not explicitly stated in GSD
- `constraints`: Extracted from plan task instructions and CONTEXT.md decisions; GSD embeds constraints in task prose

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 validation run
- `blocked_by`: Not blocked (status is draft)
- `emit_targets`: No emitter run
- `parse_warnings`: Manual translation
- `emit_warnings`: No emitter run
- `supersedes`: Original spec
- `governed_by`: GSD does not have a constitution concept

### Extensions (with justification)
- `extensions.gsd.plans_count`: 4 plans in this phase; GSD phases can have variable plan counts
- `extensions.gsd.phase_number`: Phase sequence number for sorting
- `extensions.gsd.roadmap_position`: Position in broader project roadmap (Phase 3 of 4)
- `extensions.gsd.requirements`: 13 requirement IDs mapped to this phase; IR has no requirement traceability field

### New field categories discovered
- None. All source fields map to existing IR fields or documented extensions.
