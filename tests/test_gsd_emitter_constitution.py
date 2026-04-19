"""Tests for ConstitutionNode GSD emission (D-05).

Tests emit_conventions() directly and the integration with emit_gsd().
Also covers backward-compat (no codebase/ dir without ConstitutionNode)
and a round-trip that verifies principles survive emit+parse.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from ironspec.emitters._conventions_emit import emit_conventions
from ironspec.emitters.gsd import EmitResult, build_provenance_footer, emit_gsd
from ironspec.models.constitution import ConstitutionNode


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def make_constitution(
    principles=None,
    constraints=None,
    source_tool="native",
) -> ConstitutionNode:
    """Build a test ConstitutionNode."""
    return ConstitutionNode(
        id="test-constitution",
        title="Project Conventions",
        type="constitution",
        status="done",
        source_tool=source_tool,
        principles=principles if principles is not None else [
            "Code Review: All PRs require review",
            "Testing: Unit tests required",
            "General practice",
        ],
        constraints=constraints if constraints is not None else [
            "No force pushes to main",
        ],
    )


# ---------------------------------------------------------------------------
# TestEmitConventions: unit tests for emit_conventions
# ---------------------------------------------------------------------------


class TestEmitConventions:
    """Tests for emit_conventions() function."""

    def test_produces_headings_per_principle_group(self):
        """emit_conventions groups prefixed principles under ## headings."""
        node = make_constitution(
            principles=[
                "Code Review: All PRs require review",
                "Testing: Unit tests required",
                "General practice",
            ],
            constraints=[],
        )
        content, warnings = emit_conventions(node, build_provenance_footer)

        assert "## Code Review" in content
        assert "## Testing" in content
        assert "## General" in content
        assert "All PRs require review" in content
        assert "Unit tests required" in content
        assert "General practice" in content
        assert warnings == []

    def test_includes_provenance_footer(self):
        """emit_conventions appends provenance footer."""
        node = make_constitution()
        content, warnings = emit_conventions(node, build_provenance_footer)

        assert "IronSpec Provenance" in content
        assert "test-constitution" in content

    def test_empty_principles_returns_warning(self):
        """emit_conventions with no principles returns empty string and a warning."""
        node = make_constitution(principles=[], constraints=[])
        content, warnings = emit_conventions(node, build_provenance_footer)

        assert content == ""
        assert len(warnings) == 1
        assert warnings[0].code == "gsd.emit.empty_constitution"

    def test_constraints_section_emitted(self):
        """emit_conventions includes ## Constraints section when constraints exist."""
        node = make_constitution(
            principles=["Testing: Write unit tests"],
            constraints=["No force pushes to main", "CI must pass"],
        )
        content, warnings = emit_conventions(node, build_provenance_footer)

        assert "## Constraints" in content
        assert "No force pushes to main" in content
        assert "CI must pass" in content

    def test_title_heading(self):
        """emit_conventions uses # Project Conventions as top heading."""
        node = make_constitution(principles=["Testing: Write tests"], constraints=[])
        content, _ = emit_conventions(node, build_provenance_footer)

        assert content.startswith("# Project Conventions")


# ---------------------------------------------------------------------------
# TestGSDEmitterConstitution: integration tests with emit_gsd
# ---------------------------------------------------------------------------


class TestGSDEmitterConstitution:
    """Tests for ConstitutionNode handling inside emit_gsd."""

    def test_emit_gsd_produces_conventions_md(self, tmp_path):
        """emit_gsd with ConstitutionNode produces .planning/codebase/CONVENTIONS.md."""
        node = make_constitution()
        result = emit_gsd([node], tmp_path)

        conv_path = tmp_path / ".planning" / "codebase" / "CONVENTIONS.md"
        assert conv_path.exists(), "CONVENTIONS.md not created"
        content = conv_path.read_text(encoding="utf-8")
        assert "# Project Conventions" in content
        assert str(conv_path) in result.output_files

    def test_emit_gsd_without_constitution_no_codebase_dir(self, tmp_path):
        """emit_gsd without ConstitutionNode does not create .planning/codebase/."""
        from ironspec.models.spec import SpecNode

        spec = SpecNode(
            id="test-spec",
            title="My Spec",
            source_tool="native",
            acceptance_criteria=[
                {"description": "All features complete", "verifiable": True}
            ],
        )
        emit_gsd([spec], tmp_path)

        codebase_dir = tmp_path / ".planning" / "codebase"
        assert not codebase_dir.exists(), "codebase/ created unexpectedly"


# ---------------------------------------------------------------------------
# TestConventionRoundTrip: principles survive emit -> parse cycle
# ---------------------------------------------------------------------------


def _parse_conventions(content: str) -> list[str]:
    """Minimal inline parser that reconstructs the '{Heading}: {text}' format
    from the emitted CONVENTIONS.md.

    Rules:
      - Lines starting with '## ' (not 'Constraints') are headings.
      - Lines starting with '- ' under a heading become '{heading}: {text}'.
      - Lines starting with '- ' under 'General' heading become plain '{text}'.
      - Stops at the provenance footer '---'.
    """
    principles: list[str] = []
    current_heading: str | None = None
    for line in content.splitlines():
        if line.startswith("---"):
            break
        if line.startswith("## "):
            current_heading = line[3:].strip()
        elif line.startswith("- ") and current_heading:
            text = line[2:].strip()
            if current_heading == "General":
                principles.append(text)
            elif current_heading != "Constraints":
                principles.append(f"{current_heading}: {text}")
    return principles


class TestConventionRoundTrip:
    """Round-trip: ConstitutionNode -> emit_conventions -> parse -> principles preserved."""

    def test_principles_survive_round_trip(self):
        """Principles with {Heading}: {text} format survive emit and inline parse."""
        original_principles = [
            "Code Review: All PRs require review",
            "Testing: Unit tests required",
            "General practice",
        ]
        node = make_constitution(
            principles=original_principles,
            constraints=["No force pushes to main"],
        )
        content, warnings = emit_conventions(node, build_provenance_footer)
        assert warnings == []

        recovered = _parse_conventions(content)
        assert recovered == original_principles
