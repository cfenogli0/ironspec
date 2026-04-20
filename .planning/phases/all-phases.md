# Phase 1 — IR Schema

## Objective

Define and stabilize the canonical intermediate representation schema.
The schema is the contract everything else is built against.
Nothing else starts until this gate is passed.

## Must be TRUE when complete

- [ ] `docs/ir-schema.md` contains stable field set with all fields justified
- [ ] Field status reference table complete
- [ ] Known loss surface documented for GSD and SpecKit
- [ ] Edge types defined
- [ ] Versioning policy defined
- [ ] Gate 1 manual translation completed on 10 real specs
- [ ] No new field categories in final 3 of 10 translations
- [ ] Every dropped field has written justification

## Constraints

- Do not start parser implementation until Gate 1 passes
- Schema must be reviewable by a non-IronSpec engineer
- No tool-specific concepts in core schema fields

## Out of Scope

- BMAD, OpenSpec field mapping
- Schema migration tooling (premature)
- Automated schema validation (Phase 2)

---

# Phase 2 — Core Infrastructure

## Objective

Python package scaffold, schema validation, frontmatter I/O.
The foundation parsers and emitters build on.

## Must be TRUE when complete

- [ ] `ironspec` Python package installable via `pip install -e .`
- [ ] `IRDocument` dataclass matches schema exactly
- [ ] `ironspec validate <file>` correctly validates a well-formed IR node
- [ ] `ironspec validate <file>` correctly rejects: missing required fields, invalid status enum, malformed id format
- [ ] `ironspec validate <file>` returns exit code 0 on pass, 1 on error, 2 on warn
- [ ] Frontmatter read/write round-trip preserves all fields exactly
- [ ] `assert_vault_access` integration tested

## Constraints

- Python 3.11+
- Dependencies: python-frontmatter, pyyaml, click, pathlib
- No LLM calls in core package — pure Python only

---

# Phase 3 — GSD Parser + Emitter

## Objective

Parse GSD ROADMAP/phases structure into IR nodes.
Emit IR back to GSD PLAN.md format.
Pass Gate 2 round-trip on 5 real GSD specs.

## Must be TRUE when complete

- [ ] `ironspec translate --from gsd <path>` produces valid IR nodes
- [ ] Raw import node created before IR node on every parse
- [ ] All 8 GSD warning types implemented and tested
- [ ] `ironspec emit --to gsd <ir-node>` produces valid PLAN.md
- [ ] 5/5 GSD specs pass Gate 2 round-trip diff checklist
- [ ] Slice-level parsing works with `--granularity=slice`
- [ ] Source drift detection works (TC-GSD-007 passes)
- [ ] Stranger spec test: TC-GSD-008 passes (no crash on unknown format)

## Out of Scope

- GSD v2 (Pi SDK CLI) support — v1 markdown format only for now
- Auto mode flag handling beyond extensions preservation

---

# Phase 4 — SpecKit Parser + Emitter

## Objective

Parse SpecKit .specify/ structure into IR nodes.
Emit IR back to SpecKit format.
Pass Gate 2 round-trip on 5 real SpecKit specs.

## Must be TRUE when complete

- [ ] `ironspec translate --from speckit <path>` produces valid IR nodes
- [ ] Multi-file checksum tracking works (constitution, spec, plan, tasks independently)
- [ ] Constitution → constraints mapping correct
- [ ] All 9 SpecKit warning types implemented and tested
- [ ] `ironspec emit --to speckit <ir-node>` produces valid .specify/ structure
- [ ] 5/5 SpecKit specs pass Gate 2 round-trip diff checklist
- [ ] TC-SK-008 passes (graceful failure on missing specification.md)

---

# Phase 5 — DAG Wiring

## Objective

File raw import nodes and IR nodes into Obsidian vault.
Create wikilinks for DAG edges.
Obsidian templates and Dataview queries operational.

## Must be TRUE when complete

- [ ] Raw import node filed to `$VAULT_PATH/specs/imports/raw/` on every parse
- [ ] IR node filed to `$VAULT_PATH/specs/` on every successful parse
- [ ] `derived_from` wikilink correct on all IR nodes
- [ ] `depends_on` wikilinks created, stubs generated for missing deps
- [ ] All 4 Obsidian templates functional in Obsidian
- [ ] All 25 Dataview queries return correct results against a 5-node test vault
- [ ] Warning report node filed when warnings exist

## Constraints

- Vault boundary enforcement via `assert_vault_access` required
- No writes outside `$VAULT_PATH/specs/`

---

# Phase 6 — Skill Kit

## Objective

`spec-translate` Claude Code skill integrated with Project Firebird.
End-to-end test from foreign spec file to vault node.

## Must be TRUE when complete

- [ ] Skill installed at `$ACME_PLATFORM_DIR/agents/spec-translate.md`
- [ ] `/spec-translate <path>` runs end-to-end without manual intervention
- [ ] Session report filed to vault on every run
- [ ] Haiku handles detection and clean specs; Sonnet only called for ambiguous fields
- [ ] Project Firebird vault boundary enforced
- [ ] MACHINE_ID logged in session report
- [ ] `--dry-run` mode works (parse + validate, no vault writes)
- [ ] Error handling: crash report filed to vault, no partial state left

---

# Phase 7 — Gate 3 Validation

## Objective

Run 10 stranger specs through full pipeline.
Declare schema stable and cut version 1.0.0.

## Must be TRUE when complete

- [ ] 10 stranger specs parsed with zero crashes
- [ ] Two consecutive clean batches (20 total) with no new warning categories
- [ ] Known loss surface reviewed and signed off by at least one colleague
- [ ] Schema version bumped to 1.0.0
- [ ] CHANGELOG.md written
- [ ] README.md written covering: what it is, quick start, schema overview, vault setup
- [ ] Shared with team
