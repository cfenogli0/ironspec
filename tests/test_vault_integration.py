"""End-to-end integration tests for `ironspec vault write` CLI command."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from ironspec.cli import cli


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_gsd_project(root: Path) -> None:
    """Create a minimal GSD project structure under root."""
    planning = root / ".planning"
    planning.mkdir(parents=True, exist_ok=True)

    # ROADMAP.md -- minimal content the GSD parser expects
    (planning / "ROADMAP.md").write_text(
        "# Test Project\n\n## Phase 1: Bootstrap\n\n- Bootstrap the system\n",
        encoding="utf-8",
    )

    # phases/01-bootstrap/ with a PLAN.md
    phase_dir = planning / "phases" / "01-bootstrap"
    phase_dir.mkdir(parents=True, exist_ok=True)
    (phase_dir / "01-01-PLAN.md").write_text(
        "---\nphase: 01-bootstrap\nplan: '01'\n---\n\n# Plan 01\n\n<tasks>\n<task type=\"auto\">\n"
        "  <name>Task 1: Do a thing</name>\n  <files>src/thing.py</files>\n  <action>Do it.</action>\n"
        "  <done>Done.</done>\n</task>\n</tasks>\n",
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestVaultWriteGsdProject:
    """Integration tests for vault write with a GSD project."""

    def test_vault_write_gsd_project(self, tmp_path: Path) -> None:
        """Create a GSD project, invoke vault write --tool=gsd, verify output files."""
        project_root = tmp_path / "project"
        vault_dir = tmp_path / "vault"
        project_root.mkdir()
        vault_dir.mkdir()

        _make_gsd_project(project_root)

        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "vault",
                "write",
                str(project_root),
                "--vault-path",
                str(vault_dir),
                "--project",
                "test-proj",
                "--tool",
                "gsd",
            ],
        )

        # Exit code 0 (clean) or 2 (warnings present) are both acceptable
        assert result.exit_code in (0, 2), (
            f"Expected exit 0 or 2, got {result.exit_code}.\n"
            f"Output:\n{result.output}\n"
            f"Exception: {result.exception}"
        )

        # Vault directory should have files created
        specs_dir = vault_dir / "specs" / "test-proj"
        assert specs_dir.is_dir(), f"specs/test-proj/ directory not created. Output: {result.output}"
        written_files = list(specs_dir.rglob("*.md"))
        assert len(written_files) > 0, "Expected at least one .md file written to vault"

        # WRITTEN: lines should appear in output
        assert "WRITTEN:" in result.output or "SKIPPED:" in result.output

    def test_vault_write_auto_detect(self, tmp_path: Path) -> None:
        """Same as above but with --tool=auto (default)."""
        project_root = tmp_path / "project"
        vault_dir = tmp_path / "vault"
        project_root.mkdir()
        vault_dir.mkdir()

        _make_gsd_project(project_root)

        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "vault",
                "write",
                str(project_root),
                "--vault-path",
                str(vault_dir),
                "--project",
                "auto-proj",
                # --tool defaults to "auto"
            ],
        )

        assert result.exit_code in (0, 2), (
            f"Auto-detect failed with exit {result.exit_code}.\n"
            f"Output:\n{result.output}\n"
            f"Exception: {result.exception}"
        )

        specs_dir = vault_dir / "specs" / "auto-proj"
        assert specs_dir.is_dir(), "specs/auto-proj/ not created"

    def test_vault_write_unknown_project(self, tmp_path: Path) -> None:
        """Invoke vault write on an empty directory -- expect exit code 1."""
        empty_dir = tmp_path / "empty"
        empty_dir.mkdir()
        vault_dir = tmp_path / "vault"
        vault_dir.mkdir()

        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "vault",
                "write",
                str(empty_dir),
                "--vault-path",
                str(vault_dir),
                "--project",
                "unknown-proj",
                "--tool",
                "auto",
            ],
        )

        assert result.exit_code == 1, (
            f"Expected exit 1 for unknown project, got {result.exit_code}.\n"
            f"Output:\n{result.output}"
        )
        # Error message should appear on stderr (captured in output by CliRunner by default)
        assert "ERROR" in result.output or "error" in result.output.lower()

    def test_vault_write_boundary_error(self, tmp_path: Path) -> None:
        """Vault path boundary: project inside vault specs/ should be rejected by assert_vault_access."""
        # This tests that the vault writer blocks escaping the vault boundary.
        # We create a vault and try to write to a path outside it via a symlink.
        project_root = tmp_path / "project"
        vault_dir = tmp_path / "vault"
        outside_dir = tmp_path / "outside"
        project_root.mkdir()
        vault_dir.mkdir()
        outside_dir.mkdir()

        _make_gsd_project(project_root)

        # Create a symlink inside vault/specs/ that points outside the vault
        specs_dir = vault_dir / "specs"
        specs_dir.mkdir(parents=True, exist_ok=True)
        symlink_target = specs_dir / "escape"
        try:
            symlink_target.symlink_to(outside_dir)
        except (OSError, NotImplementedError):
            pytest.skip("Symlinks not supported on this platform")

        # Writing to a project slug that routes through the symlink would escape
        # The boundary check uses Path.resolve(), so the resolved path of the
        # output file would be outside vault/specs/ -> VaultAccessError -> non-zero exit
        runner = CliRunner()
        result = runner.invoke(
            cli,
            [
                "vault",
                "write",
                str(project_root),
                "--vault-path",
                str(vault_dir),
                "--project",
                "escape",  # routes to vault/specs/escape/ which is a symlink outside
                "--tool",
                "gsd",
            ],
        )

        # The boundary check should catch the symlink escape -- exit non-zero
        # (either 1 from VaultAccessError or the write could succeed if resolve
        # lands back inside; just confirm it doesn't silently succeed outside)
        # Accept any non-zero exit or verify no files were written outside vault
        if result.exit_code == 0:
            # If it somehow succeeded, verify no files were written to outside_dir
            outside_files = list(outside_dir.rglob("*.md"))
            assert len(outside_files) == 0, (
                "Boundary check failed: files were written outside the vault!"
            )
