---
phase: 01-ir-schema-validation-script
plan: 01
subsystem: schema
tags: [ir-schema, pytest, yaml-frontmatter, constitution-node, test-fixtures]

# Dependency graph
requires: []
provides:
  - Updated IR schema with type field and governed_by edge (SCHM-05)
  - SCHEMA_FIELDS dict as programmatic schema definition (27 fields)
  - 8 schema contract tests validating field types, enums, and counts
  - 3 pytest fixtures (spec, constitution, parsed-spec) for downstream tests
  - 5 manually translated IR test specs (3 GSD, 1 SpecKit, 1 synthetic)
affects: [01-02-PLAN, 01-03-PLAN]

# Tech tracking
tech-stack:
  added: [pytest]
  patterns: [SCHEMA_FIELDS-dict-as-contract, yaml-frontmatter-with-markdown-body]

key-files:
  created:
    - pyproject.toml
    - tests/conftest.py
    - tests/test_schema_fields.py
    - test-specs/gsd/01-acme-platform-inventory.md
    - test-specs/gsd/02-acme-platform-config.md
    - test-specs/gsd/03-ironspec-schema.md
    - test-specs/speckit/01-spec-template.md
    - test-specs/synthetic/minimal-viable.md
  modified:
    - docs/ir-schema.md

key-decisions:
  - "SCHEMA_FIELDS dict (27 fields) is the programmatic schema definition for Phase 1; pydantic model replaces it in Phase 2"
  - "Constitution type and governed_by edge added to schema before any translations (SCHM-05, D-13)"
  - "Minimal viable spec uses source_tool=native to test schema with zero optional fields"

patterns-established:
  - "SCHEMA_FIELDS dict pattern: module-level dict mirrors docs/ir-schema.md field definitions for programmatic access"
  - "Test spec Translation Notes: every translated spec documents field mapping quality with high/medium/low confidence"
  - "Extensions require tool key and data dict with written justification per field"

requirements-completed: [SCHM-01, SCHM-05]

# Metrics
duration: 5min
completed: 2026-03-27
---

# Phase 1 Plan 01: Schema Refinement and Test Specs Summary

**IR schema with constitution node support (type enum, governed_by edge), 27-field SCHEMA_FIELDS contract, 8 passing tests, and 5 manually translated test specs**

## Performance

- **Duration:** 5 min
- **Started:** 2026-03-27T19:12:56Z
- **Completed:** 2026-03-27T19:18:17Z
- **Tasks:** 2
- **Files modified:** 9

## Accomplishments
- IR schema updated with `type: enum [spec|constitution]` in IDENTITY section and `governed_by` relationship edge with `governed-by` DAG edge type
- SCHEMA_FIELDS dict defines all 27 IR fields with types, required status, and enum values -- serves as programmatic schema definition for Plan 02 validation script
- 8 schema contract tests validate field types, required/optional/conditional status, enum values, and field count guard (20-35 range)
- 5 manually translated IR test specs provide real test data: 3 GSD (acme-platform inventory, acme-platform config, ironspec schema), 1 SpecKit (spec-template with constitution governance), 1 synthetic (minimal viable)
- Translation Notes in every spec document field mapping quality, extensions justification, and constitution mapping observations

## Task Commits

Each task was committed atomically:

1. **Task 1: Test infrastructure and schema field validation tests** - `5fae220` (feat)
2. **Task 2: Update IR schema doc and create initial translated specs** - `0beea70` (feat)

## Files Created/Modified
- `pyproject.toml` - pytest configuration (testpaths, file/function patterns)
- `tests/conftest.py` - Shared fixtures: sample_spec_frontmatter, sample_constitution_frontmatter, sample_parsed_spec_frontmatter
- `tests/test_schema_fields.py` - SCHEMA_FIELDS dict (27 fields) + 8 contract tests
- `docs/ir-schema.md` - Added type field, governed_by relationship, governed-by edge type, field status rows
- `test-specs/gsd/01-acme-platform-inventory.md` - Acme Platform Phase 1 inventory (source_tool=gsd, status=done)
- `test-specs/gsd/02-acme-platform-config.md` - Acme Platform Phase 2 config (source_tool=gsd, status=in_progress)
- `test-specs/gsd/03-ironspec-schema.md` - IronSpec Phase 1 schema (source_tool=gsd, meta-translation)
- `test-specs/speckit/01-spec-template.md` - SpecKit template feature (source_tool=speckit, governed_by constitution)
- `test-specs/synthetic/minimal-viable.md` - Only required fields (source_tool=native)

## Decisions Made
- SCHEMA_FIELDS dict has 27 fields matching docs/ir-schema.md. This is within the 20-35 guard range. Plan 02 validation script will consume this dict directly.
- Constitution type and governed_by edge added to the schema before translations began, per D-13. This ensures all test specs can reference constitution nodes.
- Minimal viable spec uses source_tool=native (not gsd/speckit) because it was written directly in IR format, not parsed from a source tool.
- SpecKit spec includes `governed_by` pointing to a constitution node ID and constitution mapping observations in the Translation Notes body -- this provides the data gathering required by D-14 and VALD-04.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed YAML parsing error in >30% constraint string**
- **Found during:** Task 2 (test-specs/gsd/03-ironspec-schema.md)
- **Issue:** Constraint string `- >30% threshold for extension-to-core promotion` caused YAML parser to interpret `>` as a block scalar indicator
- **Fix:** Quoted the constraint string to prevent YAML interpretation
- **Files modified:** test-specs/gsd/03-ironspec-schema.md
- **Verification:** Verification script passes (yaml.safe_load succeeds on all 5 specs)
- **Committed in:** 0beea70 (Task 2 commit)

---

**Total deviations:** 1 auto-fixed (1 bug)
**Impact on plan:** Minor YAML syntax fix. No scope change.

## Issues Encountered
None beyond the YAML parsing fix documented above.

## Known Stubs
None. All files contain real data and functional tests.

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- SCHEMA_FIELDS dict is ready for Plan 02 validation script to import and use for field coverage analysis
- 5 test specs are ready for Plan 02 to validate (5 more specs needed for Gate 1 in Plan 03)
- pytest infrastructure is operational for Plan 02 test_validate_coverage.py tests
- Schema is stable for initial translations; Plan 03 Gate 1 execution will confirm stability across all 10 specs

## Self-Check: PASSED

- All 10 files verified present on disk
- Both task commits (5fae220, 0beea70) found in git log
- 8 pytest tests passing
- 5 test specs validated by verification script

---
*Phase: 01-ir-schema-validation-script*
*Completed: 2026-03-27*
