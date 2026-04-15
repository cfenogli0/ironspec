---
id: speckit-webapp-auth-001
title: User Authentication System
version: "1.0.0"
schema_version: "0.1.0"
type: spec
goal: Users can authenticate with email and password, receive JWT tokens, and maintain sessions across requests with automatic token refresh
context: >-
  The web application requires user authentication before accessing protected
  resources. The auth system must handle registration, login, session
  management, and token refresh. The constitution mandates security-first
  design and library-first architecture, meaning the auth module must be
  usable as a standalone library before integration with the web framework.
acceptance_criteria:
  - description: >-
      User can register with email and password, receiving a 201 response with
      a JWT access token and refresh token
    verifiable: true
    verification_method: integration test
  - description: >-
      User can login with valid credentials, receiving a 200 response with
      access and refresh tokens
    verifiable: true
    verification_method: integration test
  - description: >-
      Requests with an expired access token receive a 401 response with a
      machine-readable error code indicating token expiration
    verifiable: true
    verification_method: unit test
  - description: >-
      Refresh token endpoint issues a new access token when given a valid
      refresh token and rotates the refresh token
    verifiable: true
    verification_method: unit test
  - description: >-
      Password hashing uses bcrypt with a minimum cost factor of 12
    verifiable: true
    verification_method: code review
  - description: >-
      All authentication endpoints are rate-limited to prevent brute force
      attacks
    verifiable: false
    verification_method: null
in_scope:
  - User registration endpoint
  - User login endpoint
  - JWT access token issuance and validation
  - Refresh token rotation
  - Password hashing and verification
  - Session middleware for protected routes
out_of_scope:
  - OAuth2 social login providers
  - Multi-factor authentication
  - Account recovery or password reset flows
  - User profile management beyond auth fields
constraints:
  - "Security-First: all auth operations must be constant-time to prevent timing attacks"
  - "Library-First: auth module must be importable and testable without the web framework"
  - "No external auth services: authentication is self-hosted, not delegated to Auth0 or similar"
  - "Token expiry: access tokens expire in 15 minutes, refresh tokens in 7 days"
depends_on: []
related: []
governed_by:
  - const-webapp-001
status: ready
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
    constitution_principles_count: 3
    user_stories:
      - "As a user, I want to register with my email so that I can access the application"
      - "As a user, I want to stay logged in across page refreshes so that I don't lose my work"
      - "As a security engineer, I want tokens to rotate on refresh so that stolen tokens have limited utility"
    task_count: 12
    task_completion_ratio: "0/12"
---

## Summary

A user authentication feature specification translated from SpecKit format. The
source project uses a constitution that mandates security-first and library-first
principles, which map to constraints in the IR with documented loss of the
constitution's richer structure (rationale, section hierarchy, principle priority).

The `governed_by` edge links this spec to the project's constitution node,
preserving the governance relationship that would be lost if constitution
principles were only flattened to constraints.

## Translation Notes

### Fields that mapped cleanly (high confidence)
- `id`: Generated from source tool + project slug + feature number
- `title`: From specification.md feature heading
- `goal`: From specification.md feature description first paragraph
- `acceptance_criteria`: From specification.md acceptance criteria checklist (6 criteria)
- `status`: ready (specification complete, not yet in implementation)
- `source_tool`: speckit (hardcoded)
- `type`: spec (feature specification)
- `governed_by`: References constitution node ID (SpecKit project has constitution.md)

### Fields that required interpretation (medium confidence)
- `context`: Synthesized from specification.md background section and constitution principles
- `in_scope`: From specification.md "In Scope" section
- `out_of_scope`: From specification.md "Out of Scope" section (high confidence for SpecKit)
- `constraints`: Constitution principles flattened to strings with section-heading prefix; this is the primary loss point

### Fields that could not be populated (unmapped)
- `last_validated`: No Gate 2 run
- `blocked_by`: Not blocked
- `emit_targets`: No emitter run
- `supersedes`: Original spec

### Extensions (with justification)
- `extensions.speckit.has_constitution`: Boolean flag for constitution.md presence
- `extensions.speckit.constitution_principles_count`: Number of principles (3) in the constitution
- `extensions.speckit.user_stories`: Original user story format preserved for fidelity analysis (flattened to AC descriptions in IR)
- `extensions.speckit.task_count`: Number of tasks in tasks.md (12); more granular than acceptance criteria
- `extensions.speckit.task_completion_ratio`: SpecKit task tracking (0/12); status derived from this

### New field categories discovered
- None. All source fields map to existing IR fields or documented extensions. The auth-specific fields (token expiry, password hashing) are spec content within acceptance_criteria, not new field categories.

### Constitution Mapping Observations
- **Constitution principles -> constraints[]**: 3 principles (Security-First, Library-First, No External Services) mapped to constraint strings
- **Information preserved**: Principle text, section grouping via prefix
- **Information lost**: Rationale paragraphs explaining why each principle exists, cross-references between principles, relative priority ordering
- **governed_by wiring**: speckit-webapp-auth-001 -> const-webapp-001 (single constitution, clean edge)
- **Assessment**: The governed_by edge adds queryability ("which specs does this constitution govern?") that constraint flattening loses entirely. For auth specs specifically, the security-first principle's rationale (explaining threat model) would be valuable if preserved in the constitution node.
