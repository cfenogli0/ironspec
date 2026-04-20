# Phase 6: Claude Code Skill - Context

**Gathered:** 2026-04-19
**Status:** Ready for planning

<domain>
## Phase Boundary

`spec-translate` Claude Code skill that runs the full IronSpec pipeline (detect source tool, parse to IR, validate, write to vault) end-to-end from a single `/spec-translate <path>` invocation. Includes a new `ironspec translate` CLI command that encapsulates the pipeline, a `--dry-run` mode, session reports, and crash-safe error handling with no partial state.

</domain>

<decisions>
## Implementation Decisions

### Skill execution model
- **D-01:** Hybrid execution. The skill is a thin shell wrapper calling the new `ironspec translate` CLI command. All core logic stays in the Python package. The skill handles UX (progress messaging, formatting terminal output) but does not perform LLM reasoning on spec content by default.
- **D-02:** LLM escalation on error-severity only. If the parser produces error-severity warnings on required fields (meaning the pipeline cannot proceed without resolution), the skill invokes Claude to help resolve the ambiguity before filing to vault. Warn/info severity warnings are handled entirely by the Python pipeline.
- **D-03:** New `ironspec translate` CLI command. Combines detect -> parse -> validate -> vault write in one shot. Also usable standalone outside the skill context. This is the primary deliverable of Phase 6 alongside the skill wrapper.

### Session & crash reports
- **D-04:** Both vault + terminal. Session report filed to vault as a markdown file (SKLL-04) AND a concise summary printed to terminal showing nodes created, warning count, and next steps. Vault report is the full record.
- **D-05:** Write-last pattern for crash safety. Parse and validate entirely in memory. Only write to vault after the full pipeline succeeds. If anything fails mid-pipeline, nothing was written -- no rollback needed. Crash report filed separately to vault on failure (SKLL-05).

### Dry-run behavior
- **D-06:** Full preview output. `--dry-run` runs parse + validate and shows: detected source tool, nodes that would be created (id, title, type, status), vault paths they would be filed to, and warning summary. Everything except actual vault writes. Same `ironspec translate --dry-run` flag works both in skill and standalone CLI.

### Environment & vault path
- **D-07:** Fully standalone. No Project Firebird dependency, no `~/.acme-platform`, no MACHINE_ID. The vault is just a directory of markdown files. No special environment required.
- **D-08:** `--vault-path` flag with env fallback. `ironspec translate <source> --vault-path <dir>` is the explicit form. Falls back to `IRONSPEC_VAULT_PATH` env var if flag not provided. No config file management.
- **D-09:** No machine identity in session reports. Reports identify by timestamp, source path, and source tool only.

### Claude's Discretion
- Skill file structure and installation mechanism (SKILL.md, tools list, agent model)
- Terminal output formatting (tables, colors, progress indicators)
- Session report markdown structure beyond the fields specified
- How to surface LLM escalation to the user when error-severity triggers it
- Whether `ironspec translate` returns structured JSON (for skill consumption) or plain text (for human use), or both via a `--json` flag

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Skill Definition (existing design doc)
- `skills/spec-translate.md` -- Original skill design. Workflow steps 1-7 define the pipeline. NOTE: Project Firebird references are obsolete per D-07; LLM model routing is narrowed to error-severity escalation per D-02.

### Requirements
- `.planning/REQUIREMENTS.md` -- SKLL-01 through SKLL-05 (skill-specific requirements)
- `.planning/ROADMAP.md` -- Phase 6 success criteria (4 criteria)

### Phase 5 (vault writer -- consumed by translate command)
- `src/ironspec/vault/writer.py` -- `write_to_vault()` API, VaultWriteResult, assert_vault_access
- `src/ironspec/vault/stub.py` -- Stub generation for missing dependency targets
- `.planning/phases/05-vault-dag-wiring/05-CONTEXT.md` -- D-12/D-13: vault writer API and idempotency decisions

### Parsers & emitters (consumed by translate command)
- `src/ironspec/parsers/gsd.py` -- GSD parser entry point (parse_gsd_project)
- `src/ironspec/parsers/speckit.py` -- SpecKit parser entry point
- `src/ironspec/emitters/gsd.py` -- GSD emitter
- `src/ironspec/emitters/speckit.py` -- SpecKit emitter

### CLI (extend with translate command)
- `src/ironspec/cli/__init__.py` -- Click group, command registration pattern
- `src/ironspec/cli/main.py` -- validate command (reference for exit code pattern)
- `src/ironspec/cli/vault.py` -- vault write command (reference for vault path handling)

### Auto-detection
- `src/ironspec/parsers/gsd.py` -- detect_source_tool() with confidence scoring (reuse for translate command detection step)

### IR Models
- `src/ironspec/models/base.py` -- IRNode, NodeType, StatusEnum
- `src/ironspec/models/warnings.py` -- ParseWarning, EmitWarning (severity levels that drive LLM escalation)

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- `write_to_vault()` in `src/ironspec/vault/writer.py`: Takes list[AnyIRNode], vault_path, project. Returns VaultWriteResult. The translate command wraps this.
- `parse_gsd_project()` / `parse_speckit_project()`: Parser entry points that return list[AnyIRNode]. Translate command calls the appropriate one based on detection.
- `validate_document()` in `src/ironspec/validate/schema.py`: Validates IR documents. Translate command validates parsed nodes before vault write.
- `detect_source_tool()` in parsers: Auto-detection with confidence score. Translate command reuses this for `--from auto`.
- Click group pattern in `src/ironspec/cli/__init__.py`: Add `translate` command following existing registration pattern.

### Established Patterns
- Lazy imports in CLI commands (keep `ironspec --help` fast)
- Exit codes: 0 (success), 1 (error), 2 (warnings)
- EmitResult with files dict and warnings list
- VaultWriteResult with files_written, files_skipped, stubs_created, warnings

### Integration Points
- New `ironspec translate` command registered in `src/ironspec/cli/__init__.py`
- Translate command orchestrates: detect -> parse -> validate -> vault write
- Skill file (SKILL.md) calls `ironspec translate` via Bash
- Session report written by vault writer or translate command to `{vault_path}/{project}/reports/`

</code_context>

<specifics>
## Specific Ideas

- The vault is just a directory of markdown files. No Obsidian-specific tooling required at runtime. The skill should work with any directory as the vault path.
- The existing `skills/spec-translate.md` design doc is a useful reference for workflow steps but its environment assumptions (Project Firebird, ~/.acme-platform, MACHINE_ID) are obsolete. The pipeline logic and error handling patterns remain valid.
- The `ironspec translate` command should be genuinely useful standalone (outside Claude Code), not just a wrapper for the skill to call. It's the primary user-facing command for the whole project.

</specifics>

<deferred>
## Deferred Ideas

- W3C PROV-DM compliant provenance model -- v2 (PROV-01)
- Vault integrity check command (`ironspec vault check`) -- v2 (TOOL-02)
- LLM-augmented parsing for all severity levels (not just error) -- future enhancement
- Config file for vault path and project defaults (.ironspec.toml) -- future if env var fallback proves insufficient

</deferred>

---

*Phase: 06-claude-code-skill*
*Context gathered: 2026-04-19*
