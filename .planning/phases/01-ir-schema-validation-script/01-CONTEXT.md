# Phase 1: IR Schema & Validation Script - Context

**Gathered:** 2026-03-27
**Status:** Ready for planning

<domain>
## Phase Boundary

Stabilize the canonical IR schema against real specs through iterative manual translation. Build a validation script that reports field coverage and loss. Gather data on constitution-as-node fidelity but defer the keep/kill decision to Phase 2. Gate 1: 10 real specs manually translated with zero new field categories in the final 3.

</domain>

<decisions>
## Implementation Decisions

### Schema format
- **D-01:** IR documents use YAML frontmatter + markdown body (Obsidian-native). Frontmatter = structured fields, body = context/narrative.
- **D-02:** Pydantic model (Phase 2) is the authoritative schema definition. JSON Schema auto-exported from pydantic for machine-readable validation without Python.
- **D-03:** `docs/ir-schema.md` remains as human documentation. The pydantic model and JSON Schema export are Phase 2 deliverables, not Phase 1.

### Validation script
- **D-04:** Standalone Python script (not a CLI subcommand). No package install required in Phase 1.
- **D-05:** Accepts single spec path by default. `--batch` flag for directory mode (auto-detect all specs in directory).
- **D-06:** Terminal table output for quick checks. `--report` flag writes full markdown coverage report.
- **D-07:** Coverage report includes: field name, mapping status (mapped/warned/unmapped/extension), confidence level, notes.
- **D-08:** Script detects extension fields crossing >30% appearance threshold and flags them for promotion decision.
- **D-09:** Script runs constitution-as-node mapping alongside constraint flattening and reports observations on both — but does NOT produce a verdict. Data gathering only.

### Test spec sourcing
- **D-10:** 10 specs total: 7 real (personal repos + open source GSD/SpecKit projects), 3 synthetic (crafted for edge cases).
- **D-11:** Even GSD/SpecKit split (~5 each across the 10).
- **D-12:** Synthetic specs designed to cover edge cases that real specs don't hit (missing sections, unusual formatting, minimal viable specs).

### Constitution node — deferred kill decision
- **D-13:** Phase 1 designs the schema WITH the constitution node type (`type: spec | constitution`, `governed_by` relationship). Schema includes it.
- **D-14:** Phase 1 gathers data: how does constitution mapping behave across the 10 test specs? Document observations.
- **D-15:** Keep/kill decision deferred to Phase 2. Once pydantic models and validation CLI exist, run real fidelity comparison: constitution node vs constraint flattening on 3+ SpecKit specs.
- **D-16:** Phase 2 kill criteria: (a) no measurable round-trip fidelity gain with real tooling, OR (b) `governed_by` wiring creates problems the pydantic model can't express cleanly.

### Claude's Discretion
- Exact terminal table formatting for validation script output
- Which specific open source GSD/SpecKit repos to source test specs from
- Synthetic spec design (which edge cases to target)
- How to structure the markdown coverage report

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### IR Schema
- `docs/ir-schema.md` — Current schema draft: field definitions, types, required/optional, known loss surface tables, extension rules, versioning policy

### Parser Specs (for understanding field mappings during manual translation)
- `docs/parser-gsd.md` — GSD field mapping table, confidence levels, warning taxonomy (8 warning types), test cases
- `docs/parser-speckit.md` — SpecKit field mapping table, constitution handling spec, warning taxonomy (9 warning types), test cases

### Emitter Specs (for understanding round-trip expectations)
- `docs/emitters.md` — Emitter contract, GSD/SpecKit field mappings, round-trip fidelity expectations per tool combination

### Validation Protocol
- `docs/validation-protocol.md` — Gate 1/2/3 process, pass criteria, failure modes, anti-patterns to watch for

### Research
- `.planning/research/PITFALLS.md` — Risk-ranked pitfalls, especially #1 (kitchen-sink schema), #2 (extensions bag), #6 (constitution complexity)
- `.planning/research/FEATURES.md` — Feature categorization, W3C PROV-DM reference for provenance research
- `.planning/research/ARCHITECTURE.md` — Component boundaries, build order, parser plugin architecture

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- No source code exists yet (greenfield). All existing assets are design docs.

### Established Patterns
- `docs/ir-schema.md` has detailed field definitions that serve as the starting point — Phase 1 stabilizes, not creates from scratch.
- Known loss surface tables already document GSD and SpecKit mapping gaps.
- Warning taxonomies (8 GSD, 9 SpecKit) are already specified.

### Integration Points
- Validation script output format should align with what Phase 2 CLI will eventually produce (terminal table + markdown report pattern).
- Schema decisions here lock the pydantic model shape in Phase 2.

</code_context>

<specifics>
## Specific Ideas

- Validation script should capture discussion points from project initialization: same-tool round-trip lossless as litmus test, >30% threshold for extension promotion, `extra: {}` requires written justification.
- The validation script is explicitly a coverage and loss analysis tool, not a parser correctness tool. Parser tests belong in Phase 3/4.
- Constitution data gathering should be concrete enough that Phase 2 can make a data-driven keep/kill decision without re-running Gate 1.

</specifics>

<deferred>
## Deferred Ideas

- JSON Schema export from pydantic — Phase 2 deliverable
- Constitution keep/kill verdict — Phase 2 gate after pydantic model exists
- Cross-tool re-import provenance research (W3C PROV-DM investigation) — Phase 3 researcher flag
- Markdown AST parsing vs regex for structural extraction — Phase 2/3 stack decision

</deferred>

---

*Phase: 01-ir-schema-validation-script*
*Context gathered: 2026-03-27*
