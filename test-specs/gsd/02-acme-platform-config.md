---
id: gsd-acme-platform-config-001
title: Acme Platform Config and Logging Foundation
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: Every script reads config from a single source with a documented precedence order and writes structured logs to rotating files
context: >-
  The Acme Platform system had config scattered across multiple .env files with no
  documented precedence. Scripts used os.environ.get with hardcoded defaults that
  could silently use wrong values. This phase establishes TOML-based config with
  env var > TOML > default precedence and JSONL structured logging.
acceptance_criteria:
  - description: >-
      Running any sync script with a missing required env var produces a
      human-readable failure message, not a Python traceback or silent wrong value
    verifiable: true
    verification_method: integration test
  - description: >-
      A TOML config file at config/acme-platform.toml is the single base config with
      no scattered env conditionals remaining for values it covers
    verifiable: true
    verification_method: code review
  - description: >-
      Log files exist after running any operational script, contain JSONL entries,
      and logs older than 30 days are absent
    verifiable: true
    verification_method: integration test
  - description: >-
      Setting an env var overrides the config file value for the same key
    verifiable: true
    verification_method: unit test
  - description: >-
      A config schema template documents every variable, its type, whether it is
      required, and its default value
    verifiable: true
    verification_method: manual QA
in_scope:
  - TOML config module (scripts/lib/config.py)
  - Config schema template (acme-platform.toml.example)
  - Secrets file (secrets.toml with 0o600 permissions)
  - JSONL logger module (scripts/lib/logger.py)
  - Migration of all 7 operational scripts to use new config and logging
out_of_scope:
  - Script logic changes beyond config/logging migration
  - New features or commands
  - Changing the secrets management approach (still file-based)
constraints:
  - Must use tomllib (Python 3.11+ stdlib), not external TOML libraries
  - Config module must not import logging module (avoids circular dependency with logger)
  - Shell scripts access config via CLI interface (python3 config.py --get section.key)
  - Secrets file permissions must be 0o600
depends_on:
  - gsd-acme-platform-inventory-001
related: []
status: in_progress
blocked_by: null
source_tool: gsd
source_file: .planning/phases/02-config-and-logging-foundation/02-01-PLAN.md
imported_at: "2026-03-27T00:00:00Z"
derived_from: null
author: the-calibrator
extensions:
  tool: gsd
  data:
    plans_count: 2
    phase_number: 2
    roadmap_position: "Phase 2 of 4"
    config_inventory:
      - section: vault
        keys: ["path", "active_context"]
      - section: calendar
        keys: ["timezone", "source"]
      - section: health
        keys: ["history_days", "fetch_days_back"]
      - section: logging
        keys: ["file_enabled", "log_dir", "retention_days"]
---

## Summary

Phase 2 of the Acme Platform tech debt cleanup project. Establishes the config and
logging foundation that all subsequent phases depend on. Replaces scattered .env
files with a single TOML config source and adds structured JSONL logging.

Plan 01 (config module) is complete with 12 passing tests. Plan 02 (logger module
and script migration) is in progress.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from project slug + phase name + sequence
- `title`: Directly from ROADMAP.md phase heading
- `goal`: Directly from ROADMAP.md phase goal
- `acceptance_criteria`: Each success criterion mapped to one AC entry (5 criteria)
- `status`: Phase partially complete; 1/2 plans done (in_progress)
- `source_tool`: GSD (hardcoded)
- `type`: spec (feature/requirement specification)
- `depends_on`: Phase 2 depends on Phase 1 (inventory); mapped to Phase 1 IR node ID

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from ROADMAP overview and plan objective; not a single direct extract
- `in_scope`: Aggregated from PLAN.md file lists and task descriptions across both plans
- `out_of_scope`: Inferred from project constraints; GSD does not have an explicit section
- `constraints`: Extracted from PLAN.md action blocks (IMPORTANT notes) and research recommendations; these are embedded in task prose, not structured data

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 validation run
- `emit_targets`: No emitter has run
- `parse_warnings`: Manual translation
- `emit_warnings`: No emitter has run
- `supersedes`: Original spec

### Extensions (with justification)
- `extensions.gsd.plans_count`: GSD phases contain multiple plans (2); no IR field for this
- `extensions.gsd.phase_number`: Phase sequence number for sorting
- `extensions.gsd.roadmap_position`: Contextual position in the broader project
- `extensions.gsd.config_inventory`: Detailed config section/key inventory from the plan; this level of implementation detail has no IR equivalent but is critical for understanding what the spec actually configures

### New field categories discovered
- None. The config_inventory extension is implementation detail, not a new conceptual field category.
