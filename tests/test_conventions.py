"""Tests for GSD convention file discovery and ConstitutionNode creation."""

from __future__ import annotations

import pytest
from pathlib import Path


class TestConventionDiscovery:
    """Tests for discover_convention_files (D-07 priority chain)."""

    def test_returns_primary_files_when_exist(self, tmp_path):
        """discover_convention_files returns .planning/codebase/ files when they exist (primary path)."""
        from ironspec.parsers._conventions import discover_convention_files

        codebase_dir = tmp_path / ".planning" / "codebase"
        codebase_dir.mkdir(parents=True)
        conventions_file = codebase_dir / "CONVENTIONS.md"
        conventions_file.write_text("# Conventions\n- Some rule")

        result = discover_convention_files(tmp_path)

        assert len(result) > 0
        assert all(str(f).endswith("CONVENTIONS.md") for f in result)
        assert all(".planning/codebase" in str(f) for f in result)

    def test_returns_fallback_when_no_primary(self, tmp_path):
        """discover_convention_files returns CLAUDE.md/AGENTS.md when .planning/codebase/ absent (fallback)."""
        from ironspec.parsers._conventions import discover_convention_files

        # No .planning/codebase/ directory, only root-level CLAUDE.md
        claude_file = tmp_path / "CLAUDE.md"
        claude_file.write_text("# Claude Instructions\n- Follow rules")

        result = discover_convention_files(tmp_path)

        assert len(result) > 0
        assert any("CLAUDE.md" in str(f) for f in result)

    def test_returns_empty_when_no_convention_files(self, tmp_path):
        """discover_convention_files returns empty list when no convention files exist."""
        from ironspec.parsers._conventions import discover_convention_files

        result = discover_convention_files(tmp_path)
        assert result == []

    def test_checks_dot_claude_claude_md_as_fallback(self, tmp_path):
        """discover_convention_files checks .claude/CLAUDE.md as part of fallback."""
        from ironspec.parsers._conventions import discover_convention_files

        dot_claude_dir = tmp_path / ".claude"
        dot_claude_dir.mkdir()
        nested_claude = dot_claude_dir / "CLAUDE.md"
        nested_claude.write_text("# Nested Claude Instructions")

        result = discover_convention_files(tmp_path)

        assert len(result) > 0
        assert any(".claude" in str(f) and "CLAUDE.md" in str(f) for f in result)


class TestConventionParsing:
    """Tests for parse_convention_files."""

    def test_produces_constitution_node_with_principles(self, tmp_path):
        """parse_convention_files produces ConstitutionNode with principles from ## heading + bullet content."""
        from ironspec.parsers._conventions import parse_convention_files
        from ironspec.parsers._registry import Registry

        convention_file = tmp_path / "CONVENTIONS.md"
        convention_file.write_text(
            "## Coding Style\n"
            "- Use snake_case for variables\n"
            "- Prefer explicit imports\n"
            "\n"
            "## Testing\n"
            "- Write unit tests for all functions\n"
        )

        registry = Registry()
        const_node, warnings = parse_convention_files(
            [convention_file], "myproject", tmp_path, registry
        )

        assert const_node is not None
        assert len(const_node.principles) > 0
        # Principles should include heading context
        principle_text = " ".join(const_node.principles)
        assert "snake_case" in principle_text or "Coding Style" in principle_text

    def test_emits_warning_for_non_bullet_content(self, tmp_path):
        """parse_convention_files emits gsd.convention_unstructured warning for non-bullet content."""
        from ironspec.parsers._conventions import parse_convention_files
        from ironspec.parsers._registry import Registry

        convention_file = tmp_path / "CONVENTIONS.md"
        convention_file.write_text(
            "## Style\n"
            "This is plain paragraph text with no bullets.\n"
            "More text that is not structured.\n"
        )

        registry = Registry()
        const_node, warnings = parse_convention_files(
            [convention_file], "myproject", tmp_path, registry
        )

        warning_codes = [w.code for w in warnings]
        assert "gsd.convention_unstructured" in warning_codes

    def test_sets_source_tool_and_convention_source_primary(self, tmp_path):
        """parse_convention_files sets source_tool='gsd' and convention_source='primary' for primary path files."""
        from ironspec.parsers._conventions import parse_convention_files
        from ironspec.parsers._registry import Registry

        codebase_dir = tmp_path / ".planning" / "codebase"
        codebase_dir.mkdir(parents=True)
        convention_file = codebase_dir / "CONVENTIONS.md"
        convention_file.write_text("## Rules\n- Follow the rules\n")

        registry = Registry()
        const_node, warnings = parse_convention_files(
            [convention_file], "myproject", tmp_path, registry
        )

        assert const_node is not None
        assert const_node.source_tool == "gsd"
        assert const_node.extensions is not None
        assert const_node.extensions["data"]["convention_source"] == "primary"

    def test_sets_convention_source_fallback(self, tmp_path):
        """parse_convention_files sets convention_source='fallback' for fallback files."""
        from ironspec.parsers._conventions import parse_convention_files
        from ironspec.parsers._registry import Registry

        # No .planning/codebase/ - root level file is fallback
        convention_file = tmp_path / "CLAUDE.md"
        convention_file.write_text("## Rules\n- Follow these rules\n")

        registry = Registry()
        const_node, warnings = parse_convention_files(
            [convention_file], "myproject", tmp_path, registry
        )

        assert const_node is not None
        assert const_node.extensions["data"]["convention_source"] == "fallback"


class TestGSDParserConventionIntegration:
    """Tests for parse_gsd_project wiring of convention files."""

    def test_gsd_parser_wires_governed_by_on_spec_node(self, tmp_path):
        """parse_gsd_project wires governed_by on SpecNode when convention files found."""
        from ironspec.parsers.gsd import parse_gsd_project

        # Create minimal GSD project structure
        planning = tmp_path / ".planning"
        planning.mkdir()
        phases_dir = planning / "phases"
        phases_dir.mkdir()

        # Create a minimal ROADMAP.md
        roadmap = planning / "ROADMAP.md"
        roadmap.write_text("# Test Project\n\nOverview text.\n")

        # Create a phase directory with a PLAN.md
        phase_dir = phases_dir / "01-first-phase"
        phase_dir.mkdir()
        plan_file = phase_dir / "01-01-PLAN.md"
        plan_file.write_text("---\nphase: 01\nplan: 01\n---\n# Phase 1 Plan\n\nSome content.\n")

        # Create a convention file
        codebase_dir = planning / "codebase"
        codebase_dir.mkdir()
        convention_file = codebase_dir / "CONVENTIONS.md"
        convention_file.write_text("## Rules\n- Follow these rules\n- Be consistent\n")

        nodes = parse_gsd_project(tmp_path)

        # Find the spec node
        spec_nodes = [n for n in nodes if n.type == "spec"]
        assert len(spec_nodes) == 1
        spec_node = spec_nodes[0]

        # SpecNode should have governed_by wired to constitution node
        assert len(spec_node.governed_by) > 0

        # Constitution node should exist
        const_nodes = [n for n in nodes if n.type == "constitution"]
        assert len(const_nodes) == 1
        assert const_nodes[0].id in spec_node.governed_by
