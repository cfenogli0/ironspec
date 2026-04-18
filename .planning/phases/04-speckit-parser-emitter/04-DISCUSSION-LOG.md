# Phase 4: SpecKit Parser & Emitter - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md -- this log preserves the alternatives considered.

**Date:** 2026-04-18
**Phase:** 04-speckit-parser-emitter
**Areas discussed:** Constitution mapping, Node hierarchy depth, Gate 2 test specs, Task correlation heuristic

---

## Constitution mapping

| Option | Description | Selected |
|--------|-------------|----------|
| ConstitutionNode + governed_by | Create a ConstitutionNode from constitution.md, link via governed_by edges. Uses the IR model as designed. Constraints[] on feature nodes come from technical-plan.md only. Parser spec needs updating. | x |
| Both: ConstitutionNode AND flatten | Create the ConstitutionNode for provenance, but ALSO copy principles into constraints[] on each feature node. Belt-and-suspenders. | |
| Flatten to constraints only | Follow existing parser spec literally. Constitution principles become constraints[] entries with warnings. Simpler but doesn't use ConstitutionNode. | |

**User's choice:** ConstitutionNode + governed_by (Recommended)
**Notes:** This is the use case ConstitutionNode was specifically kept for in Phase 2. The parser spec's "Constitution Handling" section is now outdated.

---

## Node hierarchy depth

| Option | Description | Selected |
|--------|-------------|----------|
| SpecNode -> PhaseNodes + ConstitutionNode | Each feature in specification.md becomes a PhaseNode (reusing existing type). Tasks become TaskNodes as children. Mirrors GSD structure. | x |
| Flat: SpecNode per feature only | Each feature becomes its own SpecNode. Tasks stay as acceptance_criteria. Simpler but loses task-level granularity. | |
| Custom: SpecNode -> FeatureNode (new type) | Create a new FeatureNode type. More precise but adds a new node type. | |

**User's choice:** SpecNode -> PhaseNodes + ConstitutionNode (Recommended)
**Notes:** Keeps type system stable. Cross-tool vault queries work uniformly.

---

## Gate 2 test specs

| Option | Description | Selected |
|--------|-------------|----------|
| Realistic synthetic fixtures | Create 5 .specify/ directories in test-specs/ that are structurally realistic. | |
| Mix of real + synthetic | Find 1-2 real SpecKit projects and supplement with 3-4 synthetic fixtures. | x |
| Your own projects | Use .specify/ directories from actual projects. | |

**User's choice:** Mix of real + synthetic
**Notes:** Researcher should look for real SpecKit repos. Supplement with synthetic fixtures covering edge cases.

---

## Task correlation heuristic

| Option | Description | Selected |
|--------|-------------|----------|
| Strict match + orphan pool | Tasks with explicit feature references attach to that PhaseNode. Unmatched tasks go to SpecNode with parse_warning. No guessing. | x |
| Fuzzy match with warnings | Try keyword/heading matching when explicit references absent. May misattribute. | |
| Skip correlation entirely | All tasks become children of SpecNode regardless. Simple but loses feature-task relationship. | |

**User's choice:** Strict match + orphan pool (Recommended)
**Notes:** No fuzzy matching. Explicit warnings for unmatched tasks.

---

## Claude's Discretion

- Internal module layout for SpecKit parser/emitter
- Feature boundary detection approach within specification.md
- Technical-plan.md constraint extraction heuristic details
- Status inference thresholds from tasks.md
- Whether to update docs/parser-speckit.md

## Deferred Ideas

None -- discussion stayed within phase scope.
