# IronSpec — Validation Protocol

## Purpose

Prove the IR schema is stable without tricking yourself.
Three gates. Do not skip. Do not reorder. Each gate is a prerequisite for the next.

---

## Gate 1 — Manual Translation (Schema Stability)

**Goal:** Schema stops being surprised by real data.

**Input:** 10 real specs — mix of GSD and SpecKit, from your repos.
Not toy examples. Not specs you wrote for this exercise.

**Process:**

For each spec:
- [ ] Translate every field manually into the IR YAML schema
- [ ] Document every source field that didn't fit any IR field
- [ ] Document every IR field that couldn't be populated
- [ ] Record your decision: promote to schema | drop with justification | move to extensions

**Pass Criteria:**
- [ ] Zero new field categories appear in the final 3 specs
- [ ] Every dropped field has a written justification
- [ ] Every promoted field has appeared in at least 3 of 10 specs
- [ ] Known loss surface documented in `docs/ir-schema.md` loss table

**Failure Mode:** You added 5 fields in spec 8 that you didn't need in specs 1-7.
This means you need more diverse data. Get more specs, repeat.

**Deliverable:** Updated `docs/ir-schema.md` with stable field set and complete loss table.

---

## Gate 2 — Round-Trip Fidelity (Parser/Emitter Correctness)

**Goal:** Zero silent losses. All losses produce explicit warnings.

**Input:** Same 10 specs from Gate 1. Plus parsers and emitters for both tools.

**Process for each spec:**

```
source spec
    │
    ▼ parse
IR node (v1)
    │
    ▼ emit to same tool
re-emitted spec
    │
    ▼ parse
IR node (v2)
    │
    ▼ diff v1 vs v2
```

**Diff Checklist:**
- [ ] `goal` is identical (exact string match)
- [ ] `acceptance_criteria` count is identical
- [ ] Each criterion description is semantically equivalent (not required to be verbatim)
- [ ] `constraints` count identical or higher (merging acceptable)
- [ ] `out_of_scope` items all present (order may differ)
- [ ] `depends_on` IDs identical
- [ ] No new error-severity warnings in v2 that weren't in v1
- [ ] Every diff between v1 and v2 is explained by a warning in v1 or v2

**For each failure:**
- Silent loss (diff not explained by warning) → fix the warning system
- Warning with no corresponding diff → warning is noise, remove or downgrade to info
- Field regressed on round-trip → fix the emitter

**Pass Criteria:**
- [ ] All 10 specs pass the diff checklist
- [ ] No silent losses in any spec
- [ ] Warning counts in v2 are equal to or less than v1 (round-trips get cleaner, not noisier)

**Cross-tool round-trip (bonus — run after same-tool passes):**

```
GSD spec → IR → SpecKit emit → SpecKit parse → IR
```

Accept higher loss rate here. The cross-tool known-loss table is the deliverable.

---

## Gate 3 — Stranger Specs (Generalization)

**Goal:** Schema handles data it was not designed around.

**Input:** 10 specs written by people who don't know about IronSpec.
Sources: open source repos using GSD/SpecKit, colleagues' committed specs, GitHub examples.

**Process:**

Run each spec through the full pipeline:
```bash
python -m ironspec.cli translate <spec-path> --dry-run
```

For each spec, review:
- [ ] Parser did not crash
- [ ] Required fields populated (no error-severity "required field missing" warnings)
- [ ] No new warning message text that isn't in the warning taxonomy
- [ ] No new field category in `extensions` that you haven't seen before

**Categorize any new warnings:**
- New warning in existing taxonomy → add to taxonomy, continue
- New field category in extensions that appears in 3+ stranger specs → promote to schema, restart Gate 1
- One-off extension field → document as known variation, do not promote

**Pass Criteria:**
- [ ] Zero parser crashes
- [ ] Zero new schema-level surprises in second batch of 10 stranger specs
- [ ] Two consecutive clean batches (20 total stranger specs) with no new categories

**Failure Mode:** Batch 2 surfaces a new field category that batch 1 didn't.
This means the schema is not stable yet. Promote the field, update schema,
re-run Gate 2 round-trips, then run a fresh batch of 10.

---

## Stability Declaration

Schema version 1.0.0 can be cut when:

- [ ] Gate 1 complete — no new fields in final 3 of 10 manual translations
- [ ] Gate 2 complete — 10/10 specs pass round-trip diff checklist
- [ ] Gate 3 complete — two consecutive clean batches of 10 stranger specs
- [ ] Known loss surface documented and signed off
- [ ] Warning taxonomy complete and covers all observed warnings
- [ ] At least one colleague has reviewed the schema (not just you)

Until 1.0.0: all documents carry `schema_version: 0.x.x`.
Breaking changes are acceptable at any 0.x bump.
After 1.0.0: semver policy enforced.

---

## Anti-Patterns to Watch For

**Familiarity bias (Gate 1):** Only testing specs you wrote. Fix: use stranger specs for at least 5 of the 10.

**Emitter cheating (Gate 2):** Emitter that knows about the parser and formats output to parse cleanly. Fix: ensure emitter uses only IR fields as input, nothing else.

**Parser over-fitting (Gate 3):** Parser that handles exactly the GSD/SpecKit versions you tested but breaks on slightly different formatting. Fix: test multiple GSD/SpecKit versions.

**Warning inflation:** Adding warnings for everything to avoid silent losses, making warnings useless. Fix: info-severity is fine for known losses. Warn only when the loss could affect implementation correctness.

**Schema creep under pressure:** Promoting a field to schema because one stranger spec had it. Fix: hold the 30% threshold. One spec is not evidence.
