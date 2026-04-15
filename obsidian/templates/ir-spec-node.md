---
# IR SPEC NODE TEMPLATE
# Save as: ironspec/templates/ir-spec-node.md
id: ""
title: ""
version: "0.1.0"
schema_version: "0.1.0"

goal: ""
context: ""

acceptance_criteria:
  - description: ""
    verifiable: true
    verification_method: ""

in_scope: []
out_of_scope: []
constraints: []

depends_on: []
related: []
derived_from: ""
supersedes: ""

status: draft
blocked_by: ""

source_tool: native
source_file: ""
imported_at: ""
last_validated: ""
author: ""

emit_targets: []

parse_warnings: []
emit_warnings: []

tags:
  - spec
  - "{{status}}"
---

# {{title}}

## Goal

{{goal}}

## Context

{{context}}

## Acceptance Criteria

{{#each acceptance_criteria}}
- [ ] {{description}}{{#unless verifiable}} ⚠️ requires judgment{{/unless}}
{{/each}}

## Scope

**In scope:** {{in_scope}}
**Out of scope:** {{out_of_scope}}

## Constraints

{{#each constraints}}
- {{this}}
{{/each}}

## Dependencies

{{#each depends_on}}
- [[{{this}}]]
{{/each}}

## Relationships

**Derived from:** [[{{derived_from}}]]
{{#if supersedes}}**Supersedes:** [[{{supersedes}}]]{{/if}}

## Warnings

{{#if parse_warnings}}
### Parse Warnings
{{#each parse_warnings}}
- **{{severity}}** `{{field}}`: {{message}}
{{/each}}
{{/if}}

{{#if emit_warnings}}
### Emit Warnings
{{#each emit_warnings}}
- **{{severity}}** `{{field}}`: {{message}}
{{/each}}
{{/if}}

---

## Downstream Specs

```dataview
LIST
FROM ""
WHERE contains(depends_on, this.id)
SORT title ASC
```

## Emit History

```dataview
TABLE emit_targets.tool AS "Tool", emit_targets.emitted_at AS "Emitted", emit_targets.emitted_file AS "File"
FROM ""
WHERE id = this.id
FLATTEN emit_targets
```
