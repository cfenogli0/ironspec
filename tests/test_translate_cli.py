"""Tests for ironspec translate CLI command.

Covers SKLL-02 (end-to-end pipeline), SKLL-03 (dry-run), SKLL-04 (session report),
SKLL-05 (crash report), and validation equivalence (A1 / Blocker 2).
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from ironspec.cli import cli


# ---------------------------------------------------------------------------
# TestTranslateEndToEnd (SKLL-02)
# ---------------------------------------------------------------------------


class TestTranslateEndToEnd:
    """End-to-end pipeline tests: detect -> parse -> validate -> vault write."""

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_translate_gsd_end_to_end(self, gsd_project_tree: Path, tmp_path: Path) -> None:
        runner = CliRunner()
        vault_path = str(tmp_path / "vault")
        result = runner.invoke(
            cli,
            ["translate", str(gsd_project_tree), "--vault-path", vault_path, "--project", "test-proj"],
        )
        assert "No such command" not in result.output
        assert result.exit_code in (0, 2)

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_translate_speckit_end_to_end(self, speckit_project_tree: Path, tmp_path: Path) -> None:
        runner = CliRunner()
        vault_path = str(tmp_path / "vault")
        result = runner.invoke(
            cli,
            ["translate", str(speckit_project_tree), "--vault-path", vault_path, "--project", "test-proj"],
        )
        assert "No such command" not in result.output
        assert result.exit_code in (0, 2)

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_translate_with_explicit_tool(self, gsd_project_tree: Path, tmp_path: Path) -> None:
        runner = CliRunner()
        vault_path = str(tmp_path / "vault")
        result = runner.invoke(
            cli,
            [
                "translate",
                str(gsd_project_tree),
                "--vault-path", vault_path,
                "--project", "test-proj",
                "--from", "gsd",
            ],
        )
        assert "No such command" not in result.output
        assert result.exit_code in (0, 2)

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_translate_in_help(self) -> None:
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "translate" in result.output

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_translate_bad_source_exits_nonzero(self, tmp_path: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "translate",
                str(tmp_path / "nonexistent_path_xyz"),
                "--vault-path", str(tmp_path / "vault"),
                "--project", "test-proj",
            ],
        )
        # Exit code must be non-zero AND the translate command must exist
        assert "No such command" not in result.output
        assert result.exit_code != 0


# ---------------------------------------------------------------------------
# TestTranslateDryRun (SKLL-03)
# ---------------------------------------------------------------------------


class TestTranslateDryRun:
    """Dry-run mode: parse and validate without vault writes."""

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_dry_run_no_vault_writes(self, gsd_project_tree: Path, tmp_path: Path) -> None:
        runner = CliRunner()
        vault_path = tmp_path / "vault"
        result = runner.invoke(
            cli,
            [
                "translate",
                str(gsd_project_tree),
                "--vault-path", str(vault_path),
                "--project", "test-proj",
                "--dry-run",
            ],
        )
        assert result.exit_code == 0
        assert "DRY RUN" in result.output
        assert not vault_path.exists()

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_dry_run_shows_node_preview(self, gsd_project_tree: Path, tmp_path: Path) -> None:
        runner = CliRunner()
        vault_path = str(tmp_path / "vault")
        result = runner.invoke(
            cli,
            [
                "translate",
                str(gsd_project_tree),
                "--vault-path", vault_path,
                "--project", "test-proj",
                "--dry-run",
            ],
        )
        # Output should contain node type or id information
        assert result.exit_code == 0
        # At least one node type should appear in the preview output
        assert any(
            node_type in result.output
            for node_type in ("spec", "phase", "plan", "task", "context", "research", "constitution")
        )


# ---------------------------------------------------------------------------
# TestTranslateSessionReport (SKLL-04)
# ---------------------------------------------------------------------------


class TestTranslateSessionReport:
    """Session report filed to vault on successful run."""

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_session_report_filed(self, gsd_project_tree: Path, tmp_path: Path) -> None:
        from ironspec.io.frontmatter import read_frontmatter

        runner = CliRunner()
        vault_path = tmp_path / "vault"
        result = runner.invoke(
            cli,
            [
                "translate",
                str(gsd_project_tree),
                "--vault-path", str(vault_path),
                "--project", "test-proj",
            ],
        )
        assert result.exit_code in (0, 2)

        reports_dir = vault_path / "specs" / "test-proj" / "reports"
        session_reports = list(reports_dir.glob("session-*.md"))
        assert len(session_reports) >= 1

        fm, _body = read_frontmatter(session_reports[0])
        assert fm.get("type") == "session-report"


# ---------------------------------------------------------------------------
# TestTranslateCrashReport (SKLL-05)
# ---------------------------------------------------------------------------


class TestTranslateCrashReport:
    """Crash report filed on failure; no partial vault state."""

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_crash_report_on_parse_failure(self, tmp_path: Path) -> None:
        runner = CliRunner()
        vault_path = tmp_path / "vault"
        # Empty dir -- no GSD or SpecKit project detected
        empty_dir = tmp_path / "empty_source"
        empty_dir.mkdir()
        result = runner.invoke(
            cli,
            [
                "translate",
                str(empty_dir),
                "--vault-path", str(vault_path),
                "--project", "test-proj",
            ],
        )
        assert result.exit_code == 1

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_crash_report_double_fault(self, tmp_path: Path) -> None:
        """Crash report write fails (unwritable vault path) -- no unhandled exception."""
        runner = CliRunner()
        # Use a path we cannot write to
        vault_path = tmp_path / "vault"
        empty_dir = tmp_path / "empty_source"
        empty_dir.mkdir()
        # Make vault_path a file instead of a dir to cause write failure
        vault_path.write_text("not a directory")
        result = runner.invoke(
            cli,
            [
                "translate",
                str(empty_dir),
                "--vault-path", str(vault_path),
                "--project", "test-proj",
            ],
        )
        # Should exit 1, never crash with unhandled exception
        assert result.exit_code == 1
        assert result.exception is None or isinstance(result.exception, SystemExit)

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_no_partial_state_on_error(self, tmp_path: Path) -> None:
        """Vault directory is empty/nonexistent after failed translate."""
        runner = CliRunner()
        vault_path = tmp_path / "vault"
        empty_dir = tmp_path / "empty_source"
        empty_dir.mkdir()
        result = runner.invoke(
            cli,
            [
                "translate",
                str(empty_dir),
                "--vault-path", str(vault_path),
                "--project", "test-proj",
            ],
        )
        assert result.exit_code == 1
        # No IR node files should have been written
        specs_dir = vault_path / "specs" / "test-proj"
        if specs_dir.exists():
            ir_files = [
                f for f in specs_dir.rglob("*.md")
                if "reports" not in f.parts
            ]
            assert len(ir_files) == 0


# ---------------------------------------------------------------------------
# Validation equivalence (Blocker 2 / A1)
# ---------------------------------------------------------------------------


class TestTranslateValidationEquivalence:
    """Confirms translate's in-memory Pydantic validation catches same errors as validate_document."""

    @pytest.mark.xfail(reason="translate command not yet implemented", strict=True)
    def test_translate_catches_invalid_node(self, tmp_path: Path) -> None:
        """Translate against a GSD project with a malformed spec catches invalid node."""
        runner = CliRunner()
        vault_path = tmp_path / "vault"

        # Create a GSD-like project with a PLAN file that has invalid frontmatter
        # (missing required 'id' field so AnyIRNodeAdapter.validate_python will reject it).
        # We embed a malformed spec as an IR node reference to exercise in-memory validation.
        planning = tmp_path / "malformed_source" / ".planning"
        planning.mkdir(parents=True)
        (planning / "ROADMAP.md").write_text(
            "# Bad Project\n\n## Phases\n\n- [ ] **Phase 1: Bad** - Bad phase\n",
            encoding="utf-8",
        )
        phase1 = planning / "phases" / "01-bad"
        phase1.mkdir(parents=True)
        # A PLAN with explicitly missing required field (no 'id' key)
        (phase1 / "01-01-PLAN.md").write_text(
            "---\nphase: 01-bad\nplan: 01\ntype: execute\nwave: 1\n"
            "depends_on: []\nautonomous: true\n---\n\n"
            "<objective>\nBad plan.\n</objective>\n\n"
            "<tasks>\n"
            '<task type="auto">\n'
            "  <name>Task 1: Bad</name>\n"
            "  <action>Nothing.</action>\n"
            "  <done>Done.</done>\n"
            "</task>\n"
            "</tasks>\n",
            encoding="utf-8",
        )

        result = runner.invoke(
            cli,
            [
                "translate",
                str(tmp_path / "malformed_source"),
                "--vault-path", str(vault_path),
                "--project", "test-proj",
            ],
        )
        # translate command must exist and report error on invalid node
        assert "No such command" not in result.output
        assert result.exit_code == 1
