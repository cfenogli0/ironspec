# Phase 6: Claude Code Skill - Pattern Map

**Mapped:** 2026-04-19
**Files analyzed:** 4 new/modified files
**Analogs found:** 4 / 4

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|-------------------|------|-----------|----------------|---------------|
| `src/ironspec/cli/translate.py` | command (CLI controller) | request-response, pipeline orchestration | `src/ironspec/cli/vault.py` | role-match (same CLI role, adds pipeline stages) |
| `src/ironspec/cli/__init__.py` | config (command registration) | -- | `src/ironspec/cli/__init__.py` (existing, modify) | exact |
| `.claude/skills/spec-translate/SKILL.md` | skill (shell dispatcher) | request-response | `skills/spec-translate.md` (legacy design) | partial (structure reference only; environment assumptions obsolete) |
| `tests/test_translate_cli.py` | test | request-response | `tests/test_cli.py` | exact |
| `tests/test_skill.py` | test | -- | `tests/test_cli.py` | role-match |

---

## Pattern Assignments

### `src/ironspec/cli/translate.py` (command, pipeline orchestration)

**Analog:** `src/ironspec/cli/vault.py`

**Imports pattern** (vault.py lines 1-8):
```python
from __future__ import annotations

import sys
from pathlib import Path

import click
```

**Command definition with env-var fallback** (vault.py lines 17-27 -- adapt by adding `envvar` param and new options):
```python
@click.command("write")
@click.argument("project_root", type=click.Path(exists=True, file_okay=False))
@click.option("--vault-path", required=True, type=click.Path(), help="Path to Obsidian vault root.")
@click.option("--project", required=True, help="Project slug for subdirectory routing.")
@click.option(
    "--tool",
    type=click.Choice(["gsd", "speckit", "auto"]),
    default="auto",
    help="Source tool parser to use.",
)
def vault_write(project_root: str, vault_path: str, project: str, tool: str) -> None:
```

For `translate`, `--vault-path` must add `envvar="IRONSPEC_VAULT_PATH"` per D-08. Pattern becomes:
```python
@click.option(
    "--vault-path",
    envvar="IRONSPEC_VAULT_PATH",
    required=True,
    type=click.Path(),
    help="Path to vault root. Falls back to IRONSPEC_VAULT_PATH env var.",
)
```

**Auto-detection pattern** (vault.py lines 33-63):
```python
if tool == "auto":
    from ironspec.parsers.gsd import detect_gsd
    from ironspec.parsers.speckit import detect_speckit

    gsd_result = detect_gsd(root)
    speckit_result = detect_speckit(root)
    gsd_conf = gsd_result.get("confidence", 0)
    speckit_conf = speckit_result.get("confidence", 0)

    def _conf_num(c: object) -> int:
        if c == "high":
            return 2
        if c == "low":
            return 1
        return 0

    gsd_n = _conf_num(gsd_conf)
    speckit_n = _conf_num(speckit_conf)

    if gsd_n == 0 and speckit_n == 0:
        click.echo(
            "ERROR: Could not auto-detect source tool. Use --tool to specify.",
            err=True,
        )
        sys.exit(1)
    elif gsd_n >= speckit_n:
        tool = "gsd"
    else:
        tool = "speckit"
```

**Parse dispatch pattern** (vault.py lines 65-72):
```python
if tool == "gsd":
    from ironspec.parsers.gsd import parse_gsd_project

    nodes = parse_gsd_project(root)
else:
    from ironspec.parsers.speckit import parse_speckit_project

    nodes = parse_speckit_project(root)
```

**Vault write + result iteration** (vault.py lines 74-86):
```python
from ironspec.vault import write_to_vault

result = write_to_vault(nodes, vp, project)

for f in result.files_written:
    click.echo(f"WRITTEN: {f}")
for f in result.files_skipped:
    click.echo(f"SKIPPED: {f}")
for s in result.stubs_created:
    click.echo(f"STUB: {s}")
if result.warnings:
    click.echo(f"\n{len(result.warnings)} warning(s) encountered.", err=True)
    sys.exit(2)
```

**Exit code accumulation pattern** (main.py lines 17-31):
```python
exit_code = 0
# ...evaluate results...
exit_code = max(exit_code, 1)  # error
exit_code = max(exit_code, 2)  # warnings only
sys.exit(exit_code)
```

**Session/crash report write pattern** (writer.py lines 273-322 -- adapt for session and crash reports):
```python
# From _write_warning_report in vault/writer.py
timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
report_id = f"warn-report-{timestamp}"
report_path = vault_path / "specs" / project / "reports" / f"{report_id}.md"

metadata: dict[str, Any] = {
    "id": report_id,
    "type": "warning-report",
    "generated_at": timestamp,
    ...
}
body = "\n".join(body_lines)
assert_vault_access(report_path, vault_path)
report_path.parent.mkdir(parents=True, exist_ok=True)
write_frontmatter(report_path, metadata, body)
```

Session report id prefix: `session-{timestamp}`, type: `session-report`.
Crash report id prefix: `crash-{timestamp}`, type: `crash-report`.
Both go to `{vault_path}/specs/{project}/reports/`.

**Imports needed for session/crash reporting** (writer.py lines 18-23):
```python
from datetime import datetime, timezone
from ironspec.io.frontmatter import write_frontmatter
from ironspec.vault.writer import assert_vault_access, VaultWriteResult
from ironspec.models.warnings import ParseWarning
```

---

### `src/ironspec/cli/__init__.py` (config, command registration -- modify existing)

**Analog:** `src/ironspec/cli/__init__.py` (self -- modify in place)

**Existing registration pattern** (lines 12-19):
```python
# Register subcommands
from ironspec.cli.main import validate  # noqa: E402

cli.add_command(validate)

from ironspec.cli.vault import vault  # noqa: E402

cli.add_command(vault)
```

Add `translate` following identical pattern:
```python
from ironspec.cli.translate import translate  # noqa: E402

cli.add_command(translate)
```

---

### `.claude/skills/spec-translate/SKILL.md` (skill, shell dispatcher)

**Analog:** `skills/spec-translate.md` (legacy -- structure reference only; Project Firebird section and model routing are obsolete per D-07/D-02)

The legacy file's frontmatter uses `agent: sonnet` and `tools: [Read, Write, Bash, MCP]`. Per D-01/D-02 the new skill uses `disable-model-invocation: true` and `allowed-tools: Bash(ironspec *)`.

**New SKILL.md frontmatter pattern** (from RESEARCH.md Pattern 3):
```yaml
---
name: spec-translate
description: Translate a GSD or SpecKit spec to IronSpec IR vault nodes. Use when processing a foreign spec file into the vault.
argument-hint: <spec-path> [--dry-run] [--project <slug>]
disable-model-invocation: true
allowed-tools: Bash(ironspec *)
---
```

**Bash dispatch step** (from RESEARCH.md Pattern 3):
```bash
ironspec translate $ARGUMENTS --vault-path "${IRONSPEC_VAULT_PATH}"
```

**LLM escalation branch** (from RESEARCH.md Pattern 3 -- step 2):
If command exits with code 1 and output contains `ERROR-SEVERITY`, read the crash report from vault and resolve ambiguities before re-running.

**Session report confirmation** (from legacy skills/spec-translate.md step 7 -- adapted):
Confirm session report filed to vault and surface terminal summary to user.

---

### `tests/test_translate_cli.py` (test, CLI integration)

**Analog:** `tests/test_cli.py`

**Imports pattern** (test_cli.py lines 1-13):
```python
from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from ironspec.cli import cli
from ironspec.io.frontmatter import write_frontmatter
```

**CliRunner invocation pattern** (test_cli.py lines 148-153):
```python
def test_valid_file_exits_0(self, tmp_path: Path) -> None:
    path = _make_valid_spec(tmp_path)
    runner = CliRunner()
    result = runner.invoke(cli, ["validate", str(path)])
    assert result.exit_code == 0
    assert "OK" in result.output
```

For translate tests, invoke as:
```python
result = runner.invoke(cli, ["translate", str(source_path), "--vault-path", str(tmp_path / "vault"), "--project", "test-proj"])
assert result.exit_code == 0
```

**Fixture factory pattern** (test_cli.py lines 21-33 and test_vault_writer.py lines 22-35):
```python
# test_cli.py style: write fixture files to tmp_path
def _make_valid_spec(tmp_path: Path) -> Path:
    p = tmp_path / "valid_spec.md"
    write_frontmatter(p, {...}, "Body text.\n")
    return p

# test_vault_writer.py style: construct model objects directly
def _make_spec_node(**kwargs) -> SpecNode:
    defaults = {
        "id": "test-spec-001",
        "title": "Test Spec",
        "schema_version": CURRENT_SCHEMA_VERSION,
        ...
    }
    defaults.update(kwargs)
    return SpecNode(**defaults)
```

Use GSD and SpecKit project fixtures from `tests/fixtures/` (existing conftest) for integration tests.

**Exit code assertion pattern** (test_cli.py lines 155-165):
```python
def test_invalid_file_exits_1(self, tmp_path: Path) -> None:
    ...
    assert result.exit_code == 1

def test_warnings_only_exits_2(self, tmp_path: Path) -> None:
    ...
    assert result.exit_code == 2
```

---

### `tests/test_skill.py` (test, smoke)

**Analog:** `tests/test_cli.py` (structure only -- this is a file-existence smoke test)

Pattern: no CliRunner needed. Check file exists and frontmatter parses:
```python
from pathlib import Path
from ironspec.io.frontmatter import read_frontmatter

def test_skill_file_exists() -> None:
    skill_path = Path(".claude/skills/spec-translate/SKILL.md")
    assert skill_path.exists(), f"Skill file not found at {skill_path}"

def test_skill_frontmatter_valid() -> None:
    skill_path = Path(".claude/skills/spec-translate/SKILL.md")
    fm, _ = read_frontmatter(skill_path)
    assert fm.get("name") == "spec-translate"
    assert "allowed-tools" in fm
```

Note: `read_frontmatter` works on any markdown with YAML frontmatter, not just IR nodes.

---

## Shared Patterns

### Lazy imports in CLI commands
**Source:** `src/ironspec/cli/vault.py` lines 34-35, 67-70, 74
**Apply to:** `src/ironspec/cli/translate.py` -- all heavy imports (parsers, vault writer, frontmatter)
```python
# Inside command function body, not at module top
from ironspec.parsers.gsd import detect_gsd
from ironspec.parsers.speckit import detect_speckit
```
Keeps `ironspec --help` fast. All existing commands follow this.

### Exit code semantics
**Source:** `src/ironspec/cli/main.py` lines 17-31, `src/ironspec/cli/vault.py` lines 84-86
**Apply to:** `src/ironspec/cli/translate.py`
- `0` = success, no warnings
- `1` = error (validation error, parse failure, crash)
- `2` = success with warnings only
```python
exit_code = 0
exit_code = max(exit_code, 1)
exit_code = max(exit_code, 2)
sys.exit(exit_code)
```

### Vault boundary enforcement
**Source:** `src/ironspec/vault/writer.py` lines 63-77
**Apply to:** `src/ironspec/cli/translate.py` -- session report and crash report writes
```python
from ironspec.vault.writer import assert_vault_access, VaultAccessError

assert_vault_access(report_path, vault_path)
report_path.parent.mkdir(parents=True, exist_ok=True)
write_frontmatter(report_path, metadata, body)
```

### write_frontmatter for report files
**Source:** `src/ironspec/vault/writer.py` lines 316-322, `src/ironspec/io/frontmatter.py` lines 54-68
**Apply to:** `src/ironspec/cli/translate.py` (session report, crash report)
```python
from ironspec.io.frontmatter import write_frontmatter

write_frontmatter(report_path, metadata_dict, body_text)
```
`metadata_dict` is a plain Python dict. `body_text` is a markdown string. The function handles `---` delimiters and `mkdir(parents=True)`.

### ParseWarning severity check for LLM escalation signal
**Source:** `src/ironspec/models/warnings.py` lines 11-26
**Apply to:** `src/ironspec/cli/translate.py` -- after parsing, before vault write
```python
from ironspec.models.warnings import WarningSeverity

error_sev_warnings = [
    pw for node in nodes
    for pw in node.parse_warnings
    if (pw.get("severity") if isinstance(pw, dict) else pw.severity) == WarningSeverity.error
]
if error_sev_warnings:
    click.echo(f"ERROR-SEVERITY: {len(error_sev_warnings)}", err=False)  # stdout for skill detection
    sys.exit(1)
```

### `from __future__ import annotations` header
**Source:** Every existing source file (vault.py line 1, main.py line 1, writer.py line 1)
**Apply to:** All new Python files

---

## No Analog Found

| File | Role | Data Flow | Reason |
|------|------|-----------|--------|
| `.claude/skills/spec-translate/SKILL.md` | skill | request-response | No existing Claude Code SKILL.md files in project; `skills/spec-translate.md` is a legacy design doc with a different format and obsolete environment assumptions |

The SKILL.md structure must follow RESEARCH.md Pattern 3 (sourced from Claude Code official docs) rather than any codebase analog.

---

## Metadata

**Analog search scope:** `src/ironspec/cli/`, `src/ironspec/vault/`, `src/ironspec/io/`, `src/ironspec/models/`, `tests/`, `skills/`
**Files read:** vault.py, main.py, __init__.py, writer.py, frontmatter.py, warnings.py, test_cli.py, test_vault_writer.py, spec-translate.md (legacy)
**Pattern extraction date:** 2026-04-19
