# Phase 7: Gate 3 Validation - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md -- this log preserves the alternatives considered.

**Date:** 2026-04-19
**Phase:** 07-gate-3-validation
**Areas discussed:** Stranger spec sourcing, Batch protocol & pass criteria, Loss surface documentation, Schema 1.0.0 bump scope

---

## Stranger Spec Sourcing

| Option | Description | Selected |
|--------|-------------|----------|
| Real open-source projects | Find 10+ real GSD/SpecKit projects from GitHub or vault. Highest fidelity. | ✓ |
| Synthetic fixtures | Craft 10+ specs designed to stress edge cases. Controlled but less realistic. | |
| Mix of both | 5 real + 5 synthetic. Balances realism with stress testing. | |

**User's choice:** Real open-source projects
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| Both tools equally | ~5 GSD + ~5 SpecKit per batch | ✓ |
| GSD-heavy | 7-8 GSD, 2-3 SpecKit | |
| You decide | Claude picks ratio | |

**User's choice:** Both tools equally
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| Never in any test | Simple rule -- not in Phase 1-6 tests/fixtures | |
| Never seen + different domains | Not in tests AND from different project domains than development | ✓ |
| You decide | Claude determines | |

**User's choice:** Never seen + different domains
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| I have SpecKit projects | User can point to real .specify/ directories | |
| Generate realistic ones | Create realistic .specify/ directories for Gate 3 | |
| Use other people's | Find real SpecKit projects from open-source | ✓ |

**User's choice:** Use other people's
**Notes:** None

---

## Batch Protocol & Pass Criteria

| Option | Description | Selected |
|--------|-------------|----------|
| 10 + 10 different specs | 20 unique total. Proves stability across wider variety. | ✓ |
| Same 10 twice | Proves determinism/reproducibility, narrower coverage. | |
| 10 + 10 overlapping | 15 unique total. Tests both reproducibility and breadth. | |

**User's choice:** 10 + 10 different specs
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| New code added to source | Any new warning code in parser source fails gate | |
| New pattern only | Parameterized codes with new values are fine; only novel patterns fail | ✓ |
| You decide | Claude determines | |

**User's choice:** New pattern only
**Notes:** User needed clarification on what "warning category" meant. Explained with concrete examples from codebase (gsd.unmapped_section.{X} pattern vs novel codes).

| Option | Description | Selected |
|--------|-------------|----------|
| Fix and re-run allowed | Crashes expected on first contact, fix then re-run | ✓ |
| Zero crashes on first run | Crash = gate failure | |
| You decide | Claude determines | |

**User's choice:** Fix and re-run allowed
**Notes:** None

---

## Loss Surface Documentation

| Option | Description | Selected |
|--------|-------------|----------|
| Per-warning-code breakdown | Table listing every code, when it fires, what's lost | |
| High-level categories | Group by theme with examples | ✓ |
| You decide | Claude picks detail level | |

**User's choice:** High-level categories
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| In the repo as docs/ | docs/loss-surface.md, versioned with code | ✓ |
| In the vault | Filed as vault node, Dataview queryable | |
| Both | Canonical in docs/ + vault node | |

**User's choice:** In the repo as docs/
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| Human review (you) | User reads and signs off before gate passes | ✓ |
| Automated check only | Doc exists and covers all categories | |
| You decide | Claude determines | |

**User's choice:** Human review (you)
**Notes:** None

---

## Schema 1.0.0 Bump Scope

| Option | Description | Selected |
|--------|-------------|----------|
| Changelog | CHANGELOG.md summarizing 1.0.0 stability guarantee | ✓ |
| Validator version check update | Accept 1.x.x, reject 0.x.x | ✓ |
| Field audit | Review optional/required before locking | ✓ |
| You decide | Claude determines additional scope | ✓ |

**User's choice:** All four (multi-select)
**Notes:** None

| Option | Description | Selected |
|--------|-------------|----------|
| Clean break | 1.0.0 rejects 0.x, old docs re-import from raw | ✓ |
| Read 0.x, write 1.0 | Accept both for reading, always write 1.0.0 | |
| You decide | Claude picks based on schema differences | |

**User's choice:** Clean break
**Notes:** None

---

## Claude's Discretion

- How to discover/collect real open-source projects for stranger specs
- Batch execution automation approach
- Field audit specifics
- CHANGELOG.md format
- Whether to update existing test fixtures to 1.0.0

## Deferred Ideas

None -- discussion stayed within phase scope.
