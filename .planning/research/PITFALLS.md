# Pitfalls Research — IronSpec

## 1. Kitchen-Sink Schema

**What goes wrong:** Schema grows to accommodate every tool's idiosyncrasies. Fields get added "just in case." The IR becomes a superset of all tools rather than a canonical common form.

**Warning signs:**
- Schema has >30 fields before Gate 1 is complete
- Fields added for one tool that no other tool uses
- "We might need this later" as justification for a field

**Prevention:**
- >30% appearance threshold for core promotion (already established)
- Every field requires written justification citing real spec data
- Extensions are the holding pen, not a back door to schema expansion
- Gate 1 validation on 10 real specs is the pressure test

**Phase:** 1 (schema design). This is where the damage happens or is prevented.

## 2. The Extensions Bag Anti-Pattern

**What goes wrong:** Unmapped fields get dumped into `extensions.data: {}` because it's easier than making a decision. Extensions become the real schema — untyped, unvalidated, unqueryable.

**Warning signs:**
- >50% of parsed specs have non-empty extensions
- Extensions contain data that users actually query or depend on
- "Just put it in extensions for now" becomes the default response

**Prevention:**
- Written justification required for every extension field
- Extensions audit at each schema version bump
- Validation script reports extension usage rates
- >30% threshold triggers mandatory promotion-or-rejection decision
- Phase 1 constitution node experiment: if constitution data keeps ending up in extensions, promote it

**Phase:** 1 (established as rule), ongoing (enforced by validation script)

## 3. Emitter Cheating

**What goes wrong:** The emitter for tool A knows how the parser for tool A works and formats output to parse cleanly. Round-trip tests pass but the emitter isn't producing valid tool A output — it's producing parse-friendly output.

**Warning signs:**
- Round-trip tests pass but a real user of tool A can't use the emitted output
- Emitter imports from parser module (coupling)
- Emitted output has IronSpec-specific formatting that tool A doesn't recognize

**Prevention:**
- Emitter uses ONLY IR fields as input — no access to parser internals
- Emitted output must be valid for the target tool (not just parseable by IronSpec)
- Gate 2 includes "can a real user work with the emitted spec?" check
- Separate test: emitted GSD output should work with `/gsd:plan-phase`

**Phase:** 3-4 (parser/emitter implementation). Test design prevents this.

## 4. Parser Over-Fitting

**What goes wrong:** Parser works perfectly on the 5 specs you tested but breaks on slightly different formatting. Regex-based extraction is brittle.

**Warning signs:**
- Parser assumes exact heading levels, exact punctuation, exact whitespace
- Small formatting changes cause parse failures instead of warnings
- Gate 3 stranger specs fail at high rates

**Prevention:**
- Parsers should gracefully degrade — missing sections produce warnings, not crashes
- Detection heuristics use confidence scores, not binary yes/no
- Test with stranger specs early (Gate 3 is too late to discover this)
- Consider: is there a more robust extraction method than regex? (Markdown AST parsing via `markdown-it-py` or `mistune`)

**Phase:** 3-4 (implementation), 7 (Gate 3 validation)

## 5. Warning Inflation

**What goes wrong:** Every known loss gets a warning. Every parse produces 5-10 info-level warnings. Developers ignore all warnings because there's too much noise.

**Warning signs:**
- Every GSD parse produces the same 4 info warnings (no out_of_scope, wave structure lost, etc.)
- Users never read warnings
- Warnings don't change behavior

**Prevention:**
- `info` severity for expected, known losses — these are documentation, not alerts
- `warn` severity ONLY for things that could affect implementation correctness
- `error` severity ONLY for required fields that couldn't be populated
- Consider: summary mode vs verbose mode in CLI output
- Validation protocol already calls this out as an anti-pattern — enforce it

**Phase:** 2 (warning model design), 3-4 (implementation)

## 6. Constitution Node Complexity Explosion

**What goes wrong:** Constitution as a separate node type adds complexity to every layer: schema, parsers, emitters, vault wiring, Dataview queries. The wiring is subtle (one-to-many governance, project-scoped fan-out) and errors cascade.

**Warning signs:**
- Parsers spend more time on constitution handling than spec parsing
- `governed_by` links break or go stale
- Vault queries for "specs governed by constitution X" are unreliable
- Planners and researchers can't reason about the wiring clearly

**Prevention:**
- **ESCAPE HATCH (already established):** If Phase 1 validation shows constitution nodes don't measurably improve round-trip fidelity over constraint flattening, drop it
- Keep constitution node schema minimal — principles list, governance metadata, that's it
- Test with real SpecKit constitutions early — does the round-trip work?
- Defer GSD constitution extraction entirely — let developers add manually

**Phase:** 1 (design decision), 3-4 (implementation risk). This is the highest-risk design decision in the project.

## 7. Cross-Tool Provenance Tracking Complexity

**What goes wrong:** The `Tool A → IR → Tool B → edit → re-import` chain creates provenance tracking challenges. Naive approaches (emitter writes origin marker) are fragile. Over-engineered approaches (full W3C PROV graph) add massive complexity.

**Warning signs:**
- Provenance links get lost when users edit emitted files
- The supersedes chain becomes confusing (which node is "current"?)
- Vault accumulates deprecated nodes nobody cleans up

**Prevention:**
- v1: same-tool supersedes chain (simple, reliable)
- v1: cross-tool provenance is best-effort via origin marker
- **RESEARCH FLAG:** Investigate W3C PROV-DM for cross-tool provenance modeling. The Entity/Activity/Agent model maps naturally: IR node = Entity, parse/emit = Activity, parser = Agent. May provide a cleaner model than ad-hoc supersedes chains.
- Don't solve cross-tool provenance fully in v1 — document the limitation, ship, learn from real usage

**Phase:** 2 (core model), 5 (vault wiring). Research in Phase 1.

## 8. Vault Integration Brittleness

**What goes wrong:** Wikilinks break when nodes are renamed or moved. Orphaned nodes accumulate. Dataview queries return stale results. Template changes break existing nodes.

**Warning signs:**
- Manual node edits in Obsidian break IronSpec-managed metadata
- Moving a file in Obsidian breaks `derived_from` links
- Dataview queries silently return incomplete results

**Prevention:**
- IronSpec owns `$VAULT_PATH/specs/` — no manual edits below this path
- Node IDs are stable and never change (rename = supersede + new node)
- Wikilinks use IDs, not file paths (Obsidian resolves by filename)
- Vault writer validates all wikilink targets exist (create stubs for missing deps)
- Periodic vault integrity check command: `ironspec vault check`

**Phase:** 5 (vault wiring). Design decisions in Phase 2.

## 9. Schema Migration Pain

**What goes wrong:** Schema changes during Phase 1 invalidate existing IR nodes. After 1.0.0, schema changes require migration tooling that doesn't exist.

**Warning signs:**
- IR nodes in the vault reference schema_version 0.1.0 but current schema is 0.3.0
- No way to upgrade existing nodes without re-parsing from raw imports

**Prevention:**
- Pre-1.0.0: schema changes are expected. Re-import from raw import nodes. No migration tooling needed.
- Post-1.0.0: semver policy. Minor versions add optional fields only. Major versions are rare and require explicit migration (deferred to v2).
- Raw import nodes are the migration safety net — you can always re-parse.

**Phase:** Not a v1 concern. Documented in out-of-scope.

## 10. Markdown Parsing Fragility

**What goes wrong:** GSD and SpecKit markdown formatting varies. Heading levels, list styles, checkbox formats, code fence variants — regex breaks on unexpected formatting.

**Warning signs:**
- Parser fails on valid markdown that just looks slightly different
- Adding a blank line between list items breaks acceptance_criteria extraction

**Prevention:**
- Consider using a proper markdown AST parser (`mistune` or `markdown-it-py`) instead of pure regex
- Regex for structure detection (headings, sections), AST for content extraction
- Test with at least 3 formatting variants per feature in test fixtures
- Graceful degradation: unparseable sections → warning, not crash

**Phase:** 3-4 (parser implementation). Stack decision in Phase 2.

---

## Summary: Risk-Ranked Pitfalls

| # | Pitfall | Risk | Phase | Mitigation |
|---|---------|------|-------|------------|
| 6 | Constitution complexity | **High** | 1, 3-4 | Escape hatch: drop if doesn't improve fidelity |
| 2 | Extensions bag | **High** | 1+ | >30% threshold, written justification, validation script |
| 1 | Kitchen-sink schema | **High** | 1 | Gate 1 on 10 real specs, field justification |
| 7 | Cross-tool provenance | **Medium** | 1-2 | Best-effort v1, research PROV-DM |
| 4 | Parser over-fitting | **Medium** | 3-4, 7 | Stranger specs, graceful degradation |
| 10 | Markdown fragility | **Medium** | 3-4 | AST parsing, formatting variants in fixtures |
| 3 | Emitter cheating | **Medium** | 3-4 | Separation of concerns, real-user validation |
| 5 | Warning inflation | **Low** | 2, 3-4 | Severity discipline, summary mode |
| 8 | Vault brittleness | **Low** | 5 | Stable IDs, vault integrity check |
| 9 | Schema migration | **Low** | Post-v1 | Raw imports as migration safety net |
