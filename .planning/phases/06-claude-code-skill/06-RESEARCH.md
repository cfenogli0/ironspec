# Phase 6: Claude Code Skill - Research

**Researched:** 2026-04-19
**Domain:** Claude Code skill installation, Click CLI design, write-last pipeline orchestration
**Confidence:** HIGH

## Summary

Phase 6 has two deliverables: (1) a new `ironspec translate` CLI command that chains detect -> parse -> validate -> vault write in a single invocation, and (2) a Claude Code skill file (`SKILL.md`) that wraps that command for `/spec-translate <path>` invocation. All heavy logic stays in the Python package per D-01. The skill is a thin shell caller.

The codebase is fully ready: `write_to_vault`, `parse_gsd_project`, `parse_speckit_project`, `validate_document`, and `detect_gsd/detect_speckit` all exist with stable APIs. The `vault write` command in `cli/vault.py` is the closest existing pattern for `translate` -- it handles auto-detection and vault writing but lacks pipeline integration (validate step, session report, crash report, dry-run, env-var fallback).

Claude Code skills are plain markdown files with YAML frontmatter. They live at `~/.claude/skills/<name>/SKILL.md` (personal) or `.claude/skills/<name>/SKILL.md` (project-scoped). The `/spec-translate` command becomes available immediately after the file exists -- no registration step, no compile step. Project-scoped is the right choice here: the skill is tightly coupled to this codebase.

**Primary recommendation:** Build `ironspec translate` as a new Click command in `src/ironspec/cli/translate.py`, register it in `__init__.py`, then write `.claude/skills/spec-translate/SKILL.md` as a thin Bash wrapper that calls it.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

- **D-01:** Hybrid execution. The skill is a thin shell wrapper calling `ironspec translate`. All core logic stays in Python. The skill handles UX (progress messaging, terminal formatting) but does not perform LLM reasoning on spec content by default.
- **D-02:** LLM escalation on error-severity only. If the parser produces error-severity warnings on required fields, the skill invokes Claude to resolve ambiguity before filing to vault. Warn/info severity warnings are handled entirely by the Python pipeline.
- **D-03:** New `ironspec translate` CLI command combining detect -> parse -> validate -> vault write in one shot. Usable standalone outside the skill context.
- **D-04:** Both vault + terminal. Session report filed to vault as markdown AND a concise terminal summary (nodes created, warning count, next steps).
- **D-05:** Write-last pattern. Parse and validate entirely in memory. Only write after full pipeline succeeds. No rollback needed. Crash report filed to vault on failure.
- **D-06:** `--dry-run` runs parse + validate and shows: detected source tool, nodes that would be created, vault paths, warning summary. No actual vault writes.
- **D-07:** Fully standalone. No Project Firebird dependency. Vault is just a directory of markdown files.
- **D-08:** `--vault-path` flag with `IRONSPEC_VAULT_PATH` env var fallback. No config file.
- **D-09:** No machine identity in session reports. Identify by timestamp, source path, and source tool only.

### Claude's Discretion

- Skill file structure and installation mechanism (SKILL.md, tools list, agent model)
- Terminal output formatting (tables, colors, progress indicators)
- Session report markdown structure beyond the fields specified
- How to surface LLM escalation to the user when error-severity triggers it
- Whether `ironspec translate` returns structured JSON (for skill consumption) or plain text, or both via `--json` flag

### Deferred Ideas (OUT OF SCOPE)

- W3C PROV-DM compliant provenance model (PROV-01)
- Vault integrity check command (`ironspec vault check`) (TOOL-02)
- LLM-augmented parsing for all severity levels (not just error)
- Config file for vault path and project defaults (.ironspec.toml)
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| SKLL-01 | `spec-translate` Claude Code skill installed and runnable via `/spec-translate <path>` | Skill lives at `.claude/skills/spec-translate/SKILL.md`; project-scoped; no install step beyond file creation |
| SKLL-02 | Skill runs end-to-end from foreign spec file to vault node without manual intervention | `ironspec translate` command chains existing APIs: detect -> parse -> validate -> write_to_vault |
| SKLL-03 | `--dry-run` mode parses and validates without vault writes | `ironspec translate <source> --dry-run` flag; same code path, skip `write_to_vault` call |
| SKLL-04 | Session report filed to vault on every run | Write `{vault_path}/specs/{project}/reports/session-{timestamp}.md` after `write_to_vault` succeeds |
| SKLL-05 | Error handling: crash report filed to vault, no partial state left | Write-last pattern (D-05) ensures no partial writes; crash report written in `except` block before re-raise |
</phase_requirements>

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Pipeline orchestration (detect -> parse -> validate -> write) | CLI (`ironspec translate`) | -- | D-01: all logic in Python, not in skill |
| Auto-detection of source tool | Parsers (`detect_gsd`, `detect_speckit`) | CLI (calls detectors) | Existing API; reuse from `vault write` command |
| Parse to IR nodes | Parsers (`parse_gsd_project`, `parse_speckit_project`) | -- | Existing, stable |
| Validate IR nodes | Validate (`validate_document`) | -- | Existing, stable; called per-node before write |
| Vault write | Vault writer (`write_to_vault`) | -- | Phase 5 deliverable; write-last naturally enforced |
| Session report write | CLI translate command | Vault writer (for path routing) | Translate command writes report after VaultWriteResult is returned |
| Crash report write | CLI translate command | -- | In `except` block; must not touch vault writer |
| Dry-run output | CLI translate command | -- | Skip `write_to_vault`, print preview table |
| LLM escalation on error-severity | Skill (SKILL.md) | CLI (surfaces errors via stdout/exit code) | D-02: skill layer handles LLM invocation; CLI surfaces error-severity in structured output |
| Skill invocation | Claude Code (SKILL.md) | -- | Thin Bash wrapper calling `ironspec translate` |

## Standard Stack

### Core

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| click | >=8.1 [VERIFIED: pyproject.toml] | CLI command definition, argument/option parsing | Already in project dependencies; existing commands follow this pattern |
| pydantic | >=2.10 [VERIFIED: pyproject.toml] | IR node models, warning models | Already in project |
| ruamel.yaml | >=0.18 [VERIFIED: pyproject.toml] | Frontmatter write for session/crash reports | Already used in vault writer |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| click.testing.CliRunner | (bundled with click) | Test the `translate` command without subprocess | All CLI unit tests; existing pattern in `test_cli.py` |
| pathlib.Path | stdlib | File path handling | Already universal in codebase |
| datetime / timezone | stdlib | Session report timestamps | Already used in vault writer |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Project-scoped `.claude/skills/` | Personal `~/.claude/skills/` | Project-scoped can be committed to git, visible to all contributors; personal is user-specific and not version-controlled |
| `--json` flag for machine-readable output | Structured stdout always | `--json` allows skill to parse result programmatically without screen-scraping; plain text for human use |

**Installation:**

No new dependencies. The `translate` command uses only existing project dependencies.

The skill is activated by creating `.claude/skills/spec-translate/SKILL.md`. Claude Code detects it immediately -- no restart required for edits to an existing directory.

## Architecture Patterns

### System Architecture Diagram

```
/spec-translate <path>              ironspec translate <path>
        |                                     |
  [SKILL.md wrapper]                  [cli/translate.py]
        |                                     |
   Bash: ironspec translate -------> detect_gsd / detect_speckit
                                              |
                                      parse_gsd_project /
                                      parse_speckit_project
                                              |
                                      validate_document (per node)
                                              |  error-severity?
                                         yes  |  no
                                          |   |
                              skill escalates  |
                              to Claude LLM    |
                                              |
                                      write_to_vault()   <-- only write point
                                              |
                                      VaultWriteResult
                                              |
                               write session report to vault
                                              |
                               print summary to terminal
                                              |
                                        exit 0 / 1 / 2

  On exception anywhere before write_to_vault:
        |
   write crash report to vault
        |
   exit 1
```

### Recommended Project Structure

```
src/ironspec/cli/
├── __init__.py          # Add: from ironspec.cli.translate import translate; cli.add_command(translate)
├── main.py              # Existing validate command (reference)
├── vault.py             # Existing vault write command (reference for detect pattern)
└── translate.py         # NEW: ironspec translate command

.claude/skills/
└── spec-translate/
    └── SKILL.md         # NEW: thin skill wrapper
```

### Pattern 1: Click Command with Env-Var Fallback (D-08)

`vault.py` uses `--vault-path` as a required option with no fallback. The `translate` command adds `envvar` to allow `IRONSPEC_VAULT_PATH` as fallback.

**Example:**
```python
# Source: cli/vault.py (existing pattern) + click docs
@click.command()
@click.argument("source", type=click.Path(exists=True))
@click.option(
    "--vault-path",
    envvar="IRONSPEC_VAULT_PATH",
    required=True,
    type=click.Path(),
    help="Path to vault root. Falls back to IRONSPEC_VAULT_PATH env var.",
)
@click.option("--project", required=True, help="Project slug.")
@click.option("--from", "source_tool", type=click.Choice(["gsd", "speckit", "auto"]), default="auto")
@click.option("--dry-run", is_flag=True, default=False)
def translate(source: str, vault_path: str, project: str, source_tool: str, dry_run: bool) -> None:
    ...
```

[VERIFIED: existing cli/vault.py pattern; `envvar` param is standard Click feature]

### Pattern 2: Write-Last Pipeline (D-05)

Parse and validate entirely in memory. Only call `write_to_vault` after the full pipeline succeeds. Crash report is written in the `except` block using a standalone write function (not `write_to_vault`).

```python
# Pseudocode -- write-last pattern
def translate(...):
    try:
        nodes = _parse(source_root, source_tool)
        errors = _validate_all(nodes)
        if errors and not dry_run:
            _write_crash_report(vault_path, project, source, errors)
            sys.exit(1)
        if dry_run:
            _print_dry_run_preview(nodes, vault_path, project)
            return
        result = write_to_vault(nodes, Path(vault_path), project)
        _write_session_report(vault_path, project, source, result)
        _print_terminal_summary(result)
    except Exception as exc:
        _write_crash_report(vault_path, project, source, exc)
        sys.exit(1)
```

### Pattern 3: Claude Code SKILL.md Structure

**What:** A SKILL.md file with YAML frontmatter and Bash execution steps.
**When to use:** The skill is an explicit user-invoked workflow (not auto-triggered by Claude).

```yaml
# Source: [CITED: https://code.claude.com/docs/en/skills]
---
name: spec-translate
description: Translate a GSD or SpecKit spec to vault IR nodes. Invoke with /spec-translate <path>.
argument-hint: <spec-path> [--dry-run] [--project <slug>]
disable-model-invocation: true
allowed-tools: Bash(ironspec *)
---

Translate the spec at `$ARGUMENTS` to IronSpec IR nodes and file them in the vault.

## Steps

1. Run the translate command:

```bash
ironspec translate $ARGUMENTS --vault-path "${IRONSPEC_VAULT_PATH}"
```

2. If the command exits with code 1 and the output contains error-severity warnings,
   read the crash report from the vault and resolve the ambiguities using your judgment.
   Then re-run with the resolved source.

3. Confirm the session report was filed to vault and show the terminal summary to the user.
```

Key frontmatter decisions:
- `disable-model-invocation: true` -- user-controlled workflow with vault side effects; Claude should not auto-trigger
- `allowed-tools: Bash(ironspec *)` -- pre-approves `ironspec` CLI calls without per-use confirmation [CITED: docs.claude.com/skills#pre-approve-tools]
- `$ARGUMENTS` passes the full user-provided argument string to the command [CITED: docs.claude.com/skills#pass-arguments]

### Pattern 4: Session Report Format (D-04, SKLL-04)

Session report is a vault node filed to `{vault_path}/specs/{project}/reports/session-{timestamp}.md`. Fields align with existing warning-report format in `vault/writer.py`.

```markdown
---
id: session-{timestamp}
type: session-report
generated_at: {iso8601}
source_path: {source}
source_tool: {detected_tool}
nodes_written: {count}
nodes_skipped: {count}
stubs_created: {count}
warning_count: {total}
---

# Session Report: {timestamp}

**Source:** {source_path}
**Tool:** {source_tool}
**Run at:** {iso8601}

## Nodes Created

{list of node IDs and titles}

## Warnings

{warning count by severity}

## Next Steps

{checklist based on result}
```

### Pattern 5: Crash Report Format (D-05, SKLL-05)

Crash report filed on any exception before `write_to_vault` returns. Nothing was written to vault at that point (write-last guarantee). Report goes to `{vault_path}/specs/{project}/reports/crash-{timestamp}.md`.

```markdown
---
id: crash-{timestamp}
type: crash-report
generated_at: {iso8601}
source_path: {source}
error: {exception type and message}
---

# Crash Report: {timestamp}

**Source:** {source_path}
**Error:** {exception class}: {message}

## Traceback

{traceback text}

## State at Crash

No vault writes were performed (write-last pattern).
```

### Anti-Patterns to Avoid

- **Write-then-rollback:** Never write nodes then try to delete on failure. The write-last pattern makes rollback unnecessary. [ASSUMED] risk: any deviation from write-last in the implementation.
- **Skill doing parsing logic:** The SKILL.md must not contain spec-parsing instructions. All parsing is Python. Skill only calls `ironspec translate` and handles LLM escalation on error-severity output.
- **`sys.exit` inside library code:** Exit codes belong in the CLI layer (`cli/translate.py`), not inside `write_to_vault` or parsers. Existing pattern already follows this (see `cli/main.py`).
- **`--vault-path` required without env fallback:** The `vault write` command requires `--vault-path`; `translate` must add `envvar="IRONSPEC_VAULT_PATH"` per D-08.
- **`validate_document` reads files:** `validate_document` takes a `Path` -- it reads from disk. For write-last, nodes must be written to a temp location or validated directly from model objects, OR the validation step must use Pydantic model validation directly (not `validate_document`). See Open Questions.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Argument parsing | Custom arg parser | `click` with `@click.option` | Already in project; env-var support, help text, type coercion built in |
| Vault boundary check | Custom path resolver | `assert_vault_access` in `vault/writer.py` | Symlink-safe, already tested |
| YAML frontmatter write | Direct string interpolation | `write_frontmatter` from `ironspec.io.frontmatter` | Round-trip safe; used by vault writer |
| Source tool detection | String pattern matching | `detect_gsd` / `detect_speckit` | Already implemented with confidence scoring |
| Session/crash report YAML | Manual `---\n` concatenation | Same `write_frontmatter` used by warning reports | Consistency; existing pattern in `vault/writer.py` |
| Skill invocation control | Python subprocess from skill | `Bash` tool in SKILL.md via `allowed-tools` | Claude Code native; no extra process management |

**Key insight:** The hard parts (parsing, vault writing, detection, boundary enforcement) are all done. Phase 6 is primarily glue code connecting them into a single CLI command and a one-page SKILL.md.

## Common Pitfalls

### Pitfall 1: `validate_document` Requires a File on Disk

**What goes wrong:** `validate_document(path)` reads a file. In write-last mode, IR nodes don't exist on disk yet during the validation step -- they're in memory as Pydantic models.
**Why it happens:** The validate command was designed to validate existing vault files, not in-flight IR nodes.
**How to avoid:** Two options: (a) validate IR nodes directly using `AnyIRNodeAdapter.validate_python(node.model_dump())` to check Pydantic constraints without disk I/O, or (b) write to a temp dir for validation then discard before `write_to_vault`. Option (a) is simpler and matches write-last semantics. [ASSUMED: option (a) is viable -- needs confirmation that Pydantic re-validation catches all the same errors]
**Warning signs:** Test that validates nodes before vault write fails with FileNotFoundError.

### Pitfall 2: Error-Severity Warning Check Location

**What goes wrong:** D-02 says the skill escalates on error-severity warnings. The translate command needs to surface error-severity in its exit code or structured output so the skill can branch.
**Why it happens:** The existing `validate_document` returns `ValidationResult(valid, errors, warnings)`. Parse warnings in IR nodes use `severity: error/warn/info`. These are different code paths.
**How to avoid:** After parsing, collect all `ParseWarning` objects from all nodes and check for `severity == "error"`. Exit with code 1 and print `ERROR-SEVERITY: <count>` to stdout so the skill can detect it. Or use `--json` output.
**Warning signs:** Skill cannot distinguish error-severity pipeline failure from non-recoverable crash.

### Pitfall 3: SKILL.md `$ARGUMENTS` Doesn't Split Cleanly

**What goes wrong:** User runs `/spec-translate /path/to/spec --dry-run --project myproj`. `$ARGUMENTS` expands to the full string. This works if passed directly to `ironspec translate`, but quoting/spaces in paths can break Bash expansion.
**Why it happens:** Shell word-splitting. The SKILL.md uses Bash execution for the `` !`cmd` `` pattern or explicit Bash steps.
**How to avoid:** In the SKILL.md, pass `$ARGUMENTS` directly as a string to the command -- Click handles its own argument parsing. Avoid wrapping in extra quotes. Test with paths that have spaces.
**Warning signs:** `ironspec translate: No such file or directory` when source path has spaces.

### Pitfall 4: Crash Report Write Fails (Double Fault)

**What goes wrong:** The pipeline crashes, the `except` block tries to write a crash report to vault, but the vault path doesn't exist or isn't accessible -- causing a second exception that hides the original.
**Why it happens:** Crash report writing happens in error context where the environment may be degraded.
**How to avoid:** Wrap the crash report write in its own `try/except`. On failure, print the crash details to stderr and continue to `sys.exit(1)`. Never let crash reporting suppress the original error.
**Warning signs:** Exception traceback disappears; user sees an AttributeError in the crash reporter instead of the original parse error.

### Pitfall 5: Skill in Personal vs. Project Scope

**What goes wrong:** Skill installed to `~/.claude/skills/spec-translate/` works on developer's machine but is invisible to other contributors or CI.
**Why it happens:** Personal skills at `~/.claude/` are not version-controlled.
**How to avoid:** Install to `.claude/skills/spec-translate/SKILL.md` in the project root. Commit to git. Claude Code loads project-scoped skills automatically.
**Warning signs:** `/spec-translate` not found in another environment; CI run doesn't have the skill.

## Code Examples

### Existing: Auto-Detection Pattern (from `cli/vault.py`)

```python
# Source: src/ironspec/cli/vault.py (existing, VERIFIED)
from ironspec.parsers.gsd import detect_gsd
from ironspec.parsers.speckit import detect_speckit

gsd_result = detect_gsd(root)
speckit_result = detect_speckit(root)

def _conf_num(c: object) -> int:
    if c == "high": return 2
    if c == "low": return 1
    return 0

gsd_n = _conf_num(gsd_result.get("confidence", 0))
speckit_n = _conf_num(speckit_result.get("confidence", 0))

if gsd_n == 0 and speckit_n == 0:
    click.echo("ERROR: Could not auto-detect source tool.", err=True)
    sys.exit(1)
tool = "gsd" if gsd_n >= speckit_n else "speckit"
```

### Existing: `write_to_vault` Signature (from `vault/writer.py`)

```python
# Source: src/ironspec/vault/writer.py (VERIFIED)
def write_to_vault(
    nodes: list,
    vault_path: Path,
    project: str,
) -> VaultWriteResult:
    # Returns VaultWriteResult(files_written, files_skipped, stubs_created, warnings)
```

### Existing: `write_frontmatter` Usage

```python
# Source: src/ironspec/vault/writer.py line 321 (VERIFIED)
write_frontmatter(report_path, metadata_dict, body_text)
```

### Existing: Exit Code Pattern (from `cli/main.py`)

```python
# Source: src/ironspec/cli/main.py (VERIFIED)
exit_code = 0
# ...evaluate results...
exit_code = max(exit_code, 1)  # or 2
sys.exit(exit_code)
```

### New: SKILL.md File Structure

```yaml
# Source: [CITED: https://code.claude.com/docs/en/skills#frontmatter-reference]
---
name: spec-translate
description: Translate a GSD or SpecKit spec to IronSpec IR vault nodes. Use when processing a foreign spec file into the vault.
argument-hint: <spec-path> [--dry-run] [--project <slug>]
disable-model-invocation: true
allowed-tools: Bash(ironspec *)
---
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `.claude/commands/*.md` flat files | `.claude/skills/<name>/SKILL.md` directories | Claude Code ~2025 | Skills support supporting files and more frontmatter options; commands still work but skills are preferred |
| Project Firebird env sourcing (`~/.acme-platform`) | Standalone env var (`IRONSPEC_VAULT_PATH`) | Phase 6 design (D-07) | No dependency on external environment; works in any shell |
| `agent: sonnet` model routing in skill | `disable-model-invocation: true` + Bash dispatch | Phase 6 design (D-01/D-02) | Skill is a pure dispatcher; LLM only invoked on error-severity escalation |

**Deprecated/outdated:**
- Project Firebird integration section of `skills/spec-translate.md`: The entire "Project Firebird Integration" section and `~/.acme-platform` sourcing are obsolete per D-07. The pipeline logic and error handling patterns remain valid.
- Model routing by field complexity (haiku < 0.7 confidence escalates to sonnet): Replaced by D-02 (error-severity only triggers LLM). No model routing in the CLI.

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Pydantic re-validation via `AnyIRNodeAdapter.validate_python(node.model_dump())` catches the same errors as `validate_document()` for in-memory nodes | Pitfall 1, Pattern 2 | Would need temp-dir approach for write-last validation; more complex implementation |
| A2 | `detect_gsd` / `detect_speckit` are the canonical detection functions (not a unified `detect_source_tool`) | Standard Stack | Would need to confirm by reading full gsd.py if detection API changed |
| A3 | `.claude/skills/spec-translate/SKILL.md` at project root is automatically loaded when `claude` runs in the project directory | SKLL-01 | Skill not found; would need manual install step |
| A4 | `write_frontmatter` in `ironspec.io.frontmatter` accepts any dict as metadata for session/crash reports | Code Examples | Would need alternative YAML write approach for reports |

A2 is LOW risk -- `detect_gsd` and `detect_speckit` are already used in `cli/vault.py` (VERIFIED).
A3 is HIGH confidence per official Claude Code docs [CITED: https://code.claude.com/docs/en/skills#where-skills-live].

## Open Questions

1. **Validate in-memory vs. temp-file**
   - What we know: `validate_document()` takes a `Path`. IR nodes exist as Pydantic objects during write-last.
   - What's unclear: Whether `AnyIRNodeAdapter.validate_python()` covers all the same cross-field rules as `validate_document` (which also checks parse_warnings for severity in some paths).
   - Recommendation: In Wave 0, check `src/ironspec/validate/schema.py` fully before deciding. If `validate_document` is just a thin Pydantic wrapper, re-validate from model objects. If it does extra file-specific logic, use a temp dir.

2. **`--json` flag for skill consumption**
   - What we know: D-02 requires the skill to detect error-severity. It could check exit code 1 + scan stdout, or use `--json` flag.
   - What's unclear: Whether the skill's Bash step can reliably parse structured output vs. just checking exit code.
   - Recommendation: Start with exit code semantics (0=ok, 1=error-severity/crash, 2=warnings). Add `--json` only if skill needs richer data.

3. **Partial node validation failure**
   - What we know: The original `spec-translate.md` design describes filing passing nodes and rejecting error nodes. D-05 (write-last) implies an all-or-nothing write.
   - What's unclear: D-05 says "write-last, no rollback needed" -- does that mean all nodes write or none, even if only some have error-severity?
   - Recommendation: All-or-nothing is simpler and safer. If any node has error-severity, write nothing, file crash report. This is consistent with D-05.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3.11+ | ironspec package | [ASSUMED: yes, project runs] | unknown | -- |
| ironspec (pip install -e .) | translate command | [ASSUMED: installed] | 0.2.0 (pyproject.toml) | `pip install -e .` |
| Claude Code | SKILL.md invocation | [ASSUMED: yes, it's the runtime] | unknown | -- |

No new external dependencies required for this phase.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | pytest >= 8.0 |
| Config file | `pyproject.toml` (`[tool.pytest.ini_options]`) |
| Quick run command | `pytest tests/test_cli.py -x` |
| Full suite command | `pytest tests/ -x` |

### Phase Requirements -> Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| SKLL-01 | Skill file exists at `.claude/skills/spec-translate/SKILL.md` | smoke | `pytest tests/test_skill.py::test_skill_file_exists -x` | Wave 0 |
| SKLL-02 | `ironspec translate <source>` runs end-to-end (GSD + SpecKit fixtures) | integration | `pytest tests/test_translate_cli.py::test_translate_gsd -x` | Wave 0 |
| SKLL-02 | `ironspec translate` registers in CLI help | unit | `pytest tests/test_translate_cli.py::test_translate_in_help -x` | Wave 0 |
| SKLL-03 | `--dry-run` produces output without writing to vault | unit | `pytest tests/test_translate_cli.py::test_dry_run_no_writes -x` | Wave 0 |
| SKLL-04 | Session report written to vault after successful run | integration | `pytest tests/test_translate_cli.py::test_session_report_filed -x` | Wave 0 |
| SKLL-05 | Crash report written, no partial vault state, on exception | integration | `pytest tests/test_translate_cli.py::test_crash_report_filed -x` | Wave 0 |
| SKLL-05 | Crash report write failure does not hide original exception | unit | `pytest tests/test_translate_cli.py::test_crash_report_double_fault -x` | Wave 0 |

### Sampling Rate

- Per task commit: `pytest tests/test_translate_cli.py -x`
- Per wave merge: `pytest tests/ -x`
- Phase gate: Full suite green before `/gsd-verify-work`

### Wave 0 Gaps

- [ ] `tests/test_translate_cli.py` -- all SKLL-02 through SKLL-05 tests
- [ ] `tests/test_skill.py` -- SKLL-01 (file existence and frontmatter smoke check)
- [ ] No new conftest needed; existing `tests/fixtures/` and `conftest.py` are sufficient

## Security Domain

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | -- |
| V3 Session Management | no | -- |
| V4 Access Control | yes | `assert_vault_access` in `vault/writer.py` -- existing, enforced |
| V5 Input Validation | yes | Click type checking on `--vault-path`; `detect_gsd/detect_speckit` validate project structure |
| V6 Cryptography | no | -- |

### Known Threat Patterns

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Path traversal via `--vault-path` argument | Tampering | `assert_vault_access` enforces writes stay within `{vault_path}/specs/` (symlink-safe) |
| Arbitrary file write via crash/session report path | Tampering | Session/crash report paths constructed from `vault_path` + known subdirectory; `assert_vault_access` called before write |
| Source path outside project | Tampering | Source path is read-only (parsers never write to source); no write boundary needed on source |

## Sources

### Primary (HIGH confidence)

- Claude Code official docs [CITED: https://code.claude.com/docs/en/skills] -- SKILL.md frontmatter reference, installation paths, `$ARGUMENTS` substitution, `allowed-tools`, `disable-model-invocation`
- `src/ironspec/cli/vault.py` [VERIFIED: read in session] -- auto-detection pattern, vault write CLI reference
- `src/ironspec/vault/writer.py` [VERIFIED: read in session] -- `write_to_vault` API, `assert_vault_access`, `write_frontmatter` usage, warning report format
- `src/ironspec/cli/main.py` [VERIFIED: read in session] -- exit code pattern, lazy import pattern
- `src/ironspec/cli/__init__.py` [VERIFIED: read in session] -- command registration pattern
- `pyproject.toml` [VERIFIED: read in session] -- dependencies, entry points, test config
- `.planning/phases/06-claude-code-skill/06-CONTEXT.md` [VERIFIED: read in session] -- all locked decisions

### Secondary (MEDIUM confidence)

- `skills/spec-translate.md` [VERIFIED: read in session] -- original skill design; workflow steps 1-7 valid; environment section obsolete per D-07

### Tertiary (LOW confidence)

- None

## Metadata

**Confidence breakdown:**

- Standard stack: HIGH -- all libraries already in pyproject.toml; no new dependencies
- Architecture: HIGH -- existing APIs fully documented; integration pattern clear from `vault write` command
- Skill installation: HIGH -- verified against official Claude Code docs
- Pitfalls: MEDIUM -- A1 (Pydantic re-validation equivalence) needs code verification in Wave 0

**Research date:** 2026-04-19
**Valid until:** 2026-05-19 (skill API is stable; CLI pattern is stable)
