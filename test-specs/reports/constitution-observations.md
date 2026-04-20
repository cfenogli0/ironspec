# Constitution Observations -- Phase 1 Data Gathering

## Purpose
Data gathering for Phase 2 keep/kill decision on constitution-as-node (SCHM-05).
This document records observations ONLY. No verdict is produced here (per D-09).

## Specs with Constitution Data

### speckit-template-feature-001 (Spec 06)
- **has_constitution**: true
- **governed_by**: ["const-speckit-project-001"]
- **Constraints after flattening**: 4 constraints
  - "Library-First: features must begin as standalone libraries before integration"
  - "TDD: tests written before implementation code"
  - "No external dependencies without explicit justification"
  - "Documentation ships with code, not after"
- **Information preserved in governed_by node**: Constitution relationship edge (governed_by), constraint text strings, governance node ID reference. Enables Dataview query: "which specs are governed by const-speckit-project-001?"
- **Information lost in flattening**: Rationale paragraphs under each principle, hierarchical structure within sections, relative importance/priority of principles
- **Wiring complexity**: Simple -- single constitution node referenced (1 governed_by ID)

### speckit-webapp-auth-001 (Spec 08)
- **has_constitution**: true
- **governed_by**: ["const-webapp-001"]
- **Constraints after flattening**: 4 constraints
  - "Security-First: all auth operations must be constant-time to prevent timing attacks"
  - "Library-First: auth module must be importable and testable without the web framework"
  - "No external auth services: authentication is self-hosted, not delegated to Auth0 or similar"
  - "Token expiry: access tokens expire in 15 minutes, refresh tokens in 7 days"
- **Information preserved in governed_by node**: Constitution relationship edge, constraint text with section-heading prefix, governance node ID. Enables querying all specs governed by same constitution.
- **Information lost in flattening**: Rationale explaining why security-first matters for auth specifically (threat model context), cross-references between principles, priority ordering (security-first is #1 for a reason)
- **Wiring complexity**: Simple -- single constitution node referenced (1 governed_by ID)

### speckit-webapp-deploy-001 (Spec 09)
- **has_constitution**: true
- **governed_by**: ["const-webapp-001"]
- **Constraints after flattening**: 3 constraints
  - "Infrastructure-as-Code: all deployment config must be version-controlled, no manual console changes"
  - "Library-First: deployment scripts must be runnable locally for testing before CI integration"
  - "Automated Verification: every deployment stage must include health check verification before proceeding"
- **Information preserved in governed_by node**: Same constitution reference as auth spec (const-webapp-001). Demonstrates many-to-one relationship: multiple specs, one constitution.
- **Information lost in flattening**: Rationale paragraphs (e.g., incident postmortem references that motivated IaC principle), cross-references between principles, the fact that deployment and auth share the same governance
- **Wiring complexity**: Simple -- single constitution, shared with auth and API specs

### speckit-webapp-api-001 (Spec 10)
- **has_constitution**: true
- **governed_by**: ["const-webapp-001"]
- **Constraints after flattening**: 3 constraints
  - "Library-First: API business logic must be importable and testable without HTTP framework"
  - "Security-First: every endpoint must validate input and enforce rate limits before processing"
  - "Backward Compatibility: v1 endpoints must remain stable once published; breaking changes require v2"
- **Information preserved in governed_by node**: Third spec linking to const-webapp-001. Demonstrates the full many-to-one pattern across a project.
- **Information lost in flattening**: Rationale for how principles interact (e.g., security-first vs backward-compatibility when fixing a security vulnerability requires a breaking change), principle priority for conflict resolution
- **Wiring complexity**: Simple -- single constitution, third of three specs governed by it

## Specs without Constitution Data

### All GSD specs (Specs 01-05)
- GSD does not have a constitution concept
- governed_by: not applicable
- No forced constitution fabrication (per docs/parser-gsd.md: "GSD parser does NOT fabricate constitutions from fragments")
- Constraints populated from GSD discuss/ phase decisions and plan instructions (low confidence, prose extraction)

### speckit-template-feature-001 (Spec 06)
- Has constitution data (listed above under "Specs with Constitution Data")

### synth-minimal-001 (Spec 07)
- No constitution data (synthetic, source_tool=native)
- governed_by: not present (only required fields populated)

### synth-missing-sections-001 (Additional Synthetic)
- No constitution data (synthetic, source_tool=native)
- governed_by: not present

### synth-extension-heavy-001 (Additional Synthetic)
- No constitution data (synthetic, source_tool=unknown)
- governed_by: not present
- Note: review_committee extension field has governance-adjacent semantics but is operational, not philosophical

## Aggregate Observations

- Specs with constitution: 4/12 (all 4 SpecKit specs)
- Specs where governed_by adds information beyond constraints: 4 (all SpecKit specs)
- Specs where flattening loses meaningful data: 4 (constitution rationale, principle hierarchy, cross-references all lost)
- Common information lost in flattening:
  - Rationale paragraphs explaining "why" behind each principle
  - Hierarchical structure within constitution sections
  - Relative priority ordering of principles
  - Cross-references between principles (how they interact in conflict)
  - The many-to-one governance relationship (multiple specs -> one constitution)
- Common information preserved by node:
  - Governance node ID (queryable relationship edge)
  - Constraint text with section-heading prefix
  - The ability to query "all specs governed by X"
  - Constitution node as a first-class DAG entity (can have its own metadata, version, status)
- Wiring complexity assessment: Simple
  - All observed cases use single-constitution governance (1 governed_by ID per spec)
  - Many-to-one pattern (3 specs -> 1 constitution) works cleanly
  - No multi-constitution governance observed yet (would increase complexity)

## Raw Data for Phase 2

```python
# Constitution observation records from validation script
observations = [
    {
        "spec_id": "speckit-template-feature-001",
        "source_tool": "speckit",
        "has_constitution": True,
        "governed_by_ids": ["const-speckit-project-001"],
        "constraints_after_flattening": [
            "Library-First: features must begin as standalone libraries before integration",
            "TDD: tests written before implementation code",
            "No external dependencies without explicit justification",
            "Documentation ships with code, not after",
        ],
        "observations": {
            "information_preserved_in_node": "Constitution relationship edge (governed_by), constraint text strings, governance node ID reference",
            "information_lost_in_flattening": "Section grouping, rationale paragraphs, hierarchical structure, relative priority of principles",
            "wiring_complexity": "Simple for single-constitution governance (1 constitution node(s) referenced)",
        },
    },
    {
        "spec_id": "speckit-webapp-auth-001",
        "source_tool": "speckit",
        "has_constitution": True,
        "governed_by_ids": ["const-webapp-001"],
        "constraints_after_flattening": [
            "Security-First: all auth operations must be constant-time to prevent timing attacks",
            "Library-First: auth module must be importable and testable without the web framework",
            "No external auth services: authentication is self-hosted, not delegated to Auth0 or similar",
            "Token expiry: access tokens expire in 15 minutes, refresh tokens in 7 days",
        ],
        "observations": {
            "information_preserved_in_node": "Constitution relationship edge (governed_by), constraint text strings, governance node ID reference",
            "information_lost_in_flattening": "Section grouping, rationale paragraphs, hierarchical structure, relative priority of principles",
            "wiring_complexity": "Simple for single-constitution governance (1 constitution node(s) referenced)",
        },
    },
    {
        "spec_id": "speckit-webapp-deploy-001",
        "source_tool": "speckit",
        "has_constitution": True,
        "governed_by_ids": ["const-webapp-001"],
        "constraints_after_flattening": [
            "Infrastructure-as-Code: all deployment config must be version-controlled, no manual console changes",
            "Library-First: deployment scripts must be runnable locally for testing before CI integration",
            "Automated Verification: every deployment stage must include health check verification before proceeding",
        ],
        "observations": {
            "information_preserved_in_node": "Constitution relationship edge (governed_by), constraint text strings, governance node ID reference",
            "information_lost_in_flattening": "Section grouping, rationale paragraphs, hierarchical structure, relative priority of principles",
            "wiring_complexity": "Simple for single-constitution governance (1 constitution node(s) referenced)",
        },
    },
    {
        "spec_id": "speckit-webapp-api-001",
        "source_tool": "speckit",
        "has_constitution": True,
        "governed_by_ids": ["const-webapp-001"],
        "constraints_after_flattening": [
            "Library-First: API business logic must be importable and testable without HTTP framework",
            "Security-First: every endpoint must validate input and enforce rate limits before processing",
            "Backward Compatibility: v1 endpoints must remain stable once published; breaking changes require v2",
        ],
        "observations": {
            "information_preserved_in_node": "Constitution relationship edge (governed_by), constraint text strings, governance node ID reference",
            "information_lost_in_flattening": "Section grouping, rationale paragraphs, hierarchical structure, relative priority of principles",
            "wiring_complexity": "Simple for single-constitution governance (1 constitution node(s) referenced)",
        },
    },
]

# Non-constitution specs (for completeness)
non_constitution_specs = [
    {"spec_id": "gsd-acme-platform-inventory-001", "source_tool": "gsd", "has_constitution": False},
    {"spec_id": "gsd-acme-platform-config-001", "source_tool": "gsd", "has_constitution": False},
    {"spec_id": "gsd-ironspec-schema-001", "source_tool": "gsd", "has_constitution": False},
    {"spec_id": "gsd-acme-platform-security-001", "source_tool": "gsd", "has_constitution": False},
    {"spec_id": "gsd-acme-platform-tests-001", "source_tool": "gsd", "has_constitution": False},
    {"spec_id": "synth-minimal-001", "source_tool": "native", "has_constitution": False},
    {"spec_id": "synth-missing-sections-001", "source_tool": "native", "has_constitution": False},
    {"spec_id": "synth-extension-heavy-001", "source_tool": "unknown", "has_constitution": False},
]
```
