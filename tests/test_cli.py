"""Tests for CLI validate command and validate_document function."""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from ironspec.cli import cli
from ironspec.io.frontmatter import write_frontmatter
from ironspec.validate.schema import ValidationResult, validate_document


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _make_valid_spec(tmp_path: Path) -> Path:
    """Create a minimal valid spec IR document."""
    p = tmp_path / "valid_spec.md"
    write_frontmatter(
        p,
        {
            "id": "test-spec",
            "title": "Test Spec",
            "type": "spec",
            "acceptance_criteria": [{"description": "it works", "verifiable": True}],
        },
        "Body text.\n",
    )
    return p


def _make_invalid_spec_missing_field(tmp_path: Path) -> Path:
    """Create a spec missing acceptance_criteria (required, min_length=1)."""
    p = tmp_path / "invalid_spec.md"
    write_frontmatter(
        p,
        {
            "id": "bad-spec",
            "title": "Bad Spec",
            "type": "spec",
            "acceptance_criteria": [],
        },
        "",
    )
    return p


def _make_invalid_type(tmp_path: Path) -> Path:
    """Create a document with an invalid type discriminator."""
    p = tmp_path / "bad_type.md"
    write_frontmatter(
        p,
        {
            "id": "bad-type",
            "title": "Bad Type",
            "type": "nonexistent",
        },
        "",
    )
    return p


def _make_valid_with_warnings(tmp_path: Path) -> Path:
    """Create a valid spec that has parse_warnings in frontmatter."""
    p = tmp_path / "with_warnings.md"
    write_frontmatter(
        p,
        {
            "id": "warn-spec",
            "title": "Warn Spec",
            "type": "spec",
            "acceptance_criteria": [{"description": "ok", "verifiable": True}],
            "parse_warnings": [
                {"code": "TEST-01", "message": "Something looks off", "severity": "info"}
            ],
        },
        "",
    )
    return p


def _make_no_frontmatter(tmp_path: Path) -> Path:
    """Create a plain markdown file without frontmatter."""
    p = tmp_path / "plain.md"
    p.write_text("# Just a heading\n\nNo frontmatter here.\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# TestValidateDocument
# ---------------------------------------------------------------------------


class TestValidateDocument:
    """Tests for validate_document() function."""

    def test_valid_document(self, tmp_path: Path) -> None:
        path = _make_valid_spec(tmp_path)
        result = validate_document(path)
        assert isinstance(result, ValidationResult)
        assert result.valid is True
        assert result.errors == []

    def test_invalid_missing_required_field(self, tmp_path: Path) -> None:
        path = _make_invalid_spec_missing_field(tmp_path)
        result = validate_document(path)
        assert result.valid is False
        assert len(result.errors) > 0

    def test_invalid_type_discriminator(self, tmp_path: Path) -> None:
        path = _make_invalid_type(tmp_path)
        result = validate_document(path)
        assert result.valid is False
        assert len(result.errors) > 0

    def test_valid_with_parse_warnings(self, tmp_path: Path) -> None:
        path = _make_valid_with_warnings(tmp_path)
        result = validate_document(path)
        assert result.valid is True
        assert len(result.warnings) > 0
        assert "Something looks off" in result.warnings[0]

    def test_no_frontmatter(self, tmp_path: Path) -> None:
        path = _make_no_frontmatter(tmp_path)
        result = validate_document(path)
        assert result.valid is False
        assert any("frontmatter" in e.lower() for e in result.errors)

    def test_nonexistent_file(self, tmp_path: Path) -> None:
        path = tmp_path / "does_not_exist.md"
        result = validate_document(path)
        assert result.valid is False
        assert any("not found" in e.lower() or "file" in e.lower() for e in result.errors)


# ---------------------------------------------------------------------------
# TestValidateCLI
# ---------------------------------------------------------------------------


class TestValidateCLI:
    """Tests for CLI 'ironspec validate' command."""

    def test_valid_file_exits_0(self, tmp_path: Path) -> None:
        path = _make_valid_spec(tmp_path)
        runner = CliRunner()
        result = runner.invoke(cli, ["validate", str(path)])
        assert result.exit_code == 0
        assert "OK" in result.output

    def test_invalid_file_exits_1(self, tmp_path: Path) -> None:
        path = _make_invalid_spec_missing_field(tmp_path)
        runner = CliRunner()
        result = runner.invoke(cli, ["validate", str(path)])
        assert result.exit_code == 1

    def test_warnings_only_exits_2(self, tmp_path: Path) -> None:
        path = _make_valid_with_warnings(tmp_path)
        runner = CliRunner()
        result = runner.invoke(cli, ["validate", str(path)])
        assert result.exit_code == 2

    def test_nonexistent_file_exits_1(self, tmp_path: Path) -> None:
        runner = CliRunner()
        result = runner.invoke(cli, ["validate", "/tmp/nonexistent_ironspec_test.md"])
        assert result.exit_code == 1

    def test_no_arguments_shows_usage(self) -> None:
        runner = CliRunner()
        result = runner.invoke(cli, ["validate"])
        # Click should show usage error when required argument is missing
        assert result.exit_code != 0
        assert "Usage" in result.output or "usage" in result.output.lower() or "Missing" in result.output

    def test_help_shows_validate(self) -> None:
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert "validate" in result.output
