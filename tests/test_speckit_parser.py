"""Tests for the SpecKit parser: detect_speckit and parse_speckit_project."""

from __future__ import annotations

from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# TestDetectSpeckit
# ---------------------------------------------------------------------------

class TestDetectSpeckit:
    """Tests for detect_speckit() confidence heuristic."""

    def test_detect_high_confidence(self, speckit_project_tree: Path):
        """Full .specify/ with all 4 files returns confidence='high'."""
        from ironspec.parsers.speckit import detect_speckit

        result = detect_speckit(speckit_project_tree)
        assert result["tool"] == "speckit"
        assert result["confidence"] == "high"
        assert result["directory"] != ""

    def test_detect_low_confidence(self, speckit_minimal_tree: Path):
        """Only specification.md returns confidence='low'."""
        from ironspec.parsers.speckit import detect_speckit

        result = detect_speckit(speckit_minimal_tree)
        assert result["confidence"] == "low"

    def test_detect_none(self, tmp_path: Path):
        """No .specify/ or .speckit/ directory returns confidence='none'."""
        from ironspec.parsers.speckit import detect_speckit

        result = detect_speckit(tmp_path)
        assert result["confidence"] == "none"

    def test_detect_speckit_fallback(self, tmp_path: Path):
        """'.speckit/' directory detected as fallback when .specify/ absent."""
        from ironspec.parsers.speckit import detect_speckit

        speckit = tmp_path / ".speckit"
        speckit.mkdir()
        (speckit / "specification.md").write_text(
            "# Project\n\n## Feature 1: Foo\n\nFoo feature.\n",
            encoding="utf-8",
        )
        (speckit / "constitution.md").write_text("# Constitution\n\n1. Principle one.\n", encoding="utf-8")
        (speckit / "tasks.md").write_text("# Tasks\n\n- [ ] Task one\n", encoding="utf-8")

        result = detect_speckit(tmp_path)
        assert result["confidence"] == "high"
        assert ".speckit" in result["directory"]


# ---------------------------------------------------------------------------
# TestParseSpeckitProject
# ---------------------------------------------------------------------------

class TestParseSpeckitProject:
    """Tests for parse_speckit_project() output node tree."""

    def _parse(self, root: Path):
        from ironspec.parsers.speckit import parse_speckit_project
        return parse_speckit_project(root)

    def test_parse_full_project(self, speckit_project_tree: Path):
        """Full project returns 9 nodes total:
        1 raw import + 1 constitution + 2 phases + 4 tasks + 1 spec.
        """
        nodes = self._parse(speckit_project_tree)
        assert len(nodes) == 9

    def test_node_types(self, speckit_project_tree: Path):
        """Node list contains the expected type distribution."""
        nodes = self._parse(speckit_project_tree)
        types = [n.type for n in nodes]
        assert types.count("context") == 1
        assert types.count("constitution") == 1
        assert types.count("phase") == 2
        assert types.count("task") == 4
        assert types.count("spec") == 1

    def test_spec_node_children(self, speckit_project_tree: Path):
        """SpecNode.children contains all PhaseNode IDs and ConstitutionNode ID."""
        nodes = self._parse(speckit_project_tree)
        spec_node = next(n for n in nodes if n.type == "spec")
        phase_ids = [n.id for n in nodes if n.type == "phase"]
        constitution_ids = [n.id for n in nodes if n.type == "constitution"]

        for pid in phase_ids:
            assert pid in spec_node.children
        for cid in constitution_ids:
            assert cid in spec_node.children

    def test_feature_extraction(self, speckit_project_tree: Path):
        """Two PhaseNodes with correct titles are produced."""
        nodes = self._parse(speckit_project_tree)
        phase_titles = sorted(n.title for n in nodes if n.type == "phase")
        assert phase_titles == ["Dashboard", "User Authentication"]

    def test_governed_by(self, speckit_project_tree: Path):
        """Each PhaseNode.governed_by points at the ConstitutionNode ID."""
        nodes = self._parse(speckit_project_tree)
        constitution_node = next(n for n in nodes if n.type == "constitution")
        phase_nodes = [n for n in nodes if n.type == "phase"]

        for pn in phase_nodes:
            assert pn.governed_by == [constitution_node.id]

    def test_constitution_node(self, speckit_project_tree: Path):
        """ConstitutionNode has 3 principles and type='constitution'."""
        nodes = self._parse(speckit_project_tree)
        cn = next(n for n in nodes if n.type == "constitution")
        assert cn.type == "constitution"
        assert len(cn.principles) == 3

    def test_constraints_from_tech_plan(self, speckit_project_tree: Path):
        """PhaseNodes have constraints from technical-plan.md (3 items)."""
        nodes = self._parse(speckit_project_tree)
        phase_nodes = [n for n in nodes if n.type == "phase"]
        for pn in phase_nodes:
            assert len(pn.constraints) == 3

    def test_task_correlation(self, speckit_project_tree: Path):
        """Tasks are grouped under correct PhaseNodes by feature heading."""
        nodes = self._parse(speckit_project_tree)
        feature1 = next(n for n in nodes if n.type == "phase" and "Authentication" in n.title)
        feature2 = next(n for n in nodes if n.type == "phase" and "Dashboard" in n.title)

        # Feature 1 should have 2 tasks, Feature 2 should have 2 tasks
        assert len(feature1.children) == 2
        assert len(feature2.children) == 2

    def test_orphan_tasks(self, tmp_path: Path):
        """Task with no feature heading becomes SpecNode child with speckit.task_unmatched warning."""
        specify = tmp_path / ".specify"
        specify.mkdir()
        (specify / "specification.md").write_text(
            "# Orphan Test\n\n## Feature 1: Alpha\n\nAlpha feature.\n",
            encoding="utf-8",
        )
        # Orphan task appears BEFORE any ## Feature heading so feature_ref=None
        (specify / "tasks.md").write_text(
            "# Tasks\n\n"
            "- [ ] Orphan task before any feature section\n\n"
            "## Feature 1: Alpha\n\n"
            "- [x] Matched task\n",
            encoding="utf-8",
        )

        from ironspec.parsers.speckit import parse_speckit_project
        nodes = parse_speckit_project(tmp_path)

        spec_node = next(n for n in nodes if n.type == "spec")
        task_nodes = [n for n in nodes if n.type == "task"]

        orphan_tasks = [
            t for t in task_nodes
            if any(
                w.get("code") == "speckit.task_unmatched"
                for w in (t.parse_warnings or [])
            )
        ]
        assert len(orphan_tasks) >= 1
        for ot in orphan_tasks:
            assert ot.id in spec_node.children

    def test_raw_import_single(self, speckit_project_tree: Path):
        """Exactly 1 ContextNode with raw_import=True is produced."""
        nodes = self._parse(speckit_project_tree)
        raw_imports = [
            n for n in nodes
            if n.type == "context"
            and isinstance(n.extensions, dict)
            and n.extensions.get("data", {}).get("raw_import") is True
        ]
        assert len(raw_imports) == 1

    def test_raw_import_checksums(self, speckit_project_tree: Path):
        """Raw import extensions.data.checksums has entries for each present file."""
        nodes = self._parse(speckit_project_tree)
        raw_import = next(
            n for n in nodes
            if n.type == "context"
            and isinstance(n.extensions, dict)
            and n.extensions.get("data", {}).get("raw_import") is True
        )
        checksums = raw_import.extensions["data"]["checksums"]
        # All 4 files should be present
        assert "specification.md" in checksums
        assert "constitution.md" in checksums
        assert "technical-plan.md" in checksums
        assert "tasks.md" in checksums
        for chk in checksums.values():
            assert len(chk) == 64  # SHA-256 hex length

    def test_status_inference(self, speckit_project_tree: Path):
        """Feature with mix of done/not-done tasks gets in_progress status."""
        nodes = self._parse(speckit_project_tree)
        feature1 = next(n for n in nodes if n.type == "phase" and "Authentication" in n.title)
        # Feature 1 has 1 done + 1 not-done task -> in_progress
        assert feature1.status == "in_progress"

    def test_minimal_project(self, speckit_minimal_tree: Path):
        """Minimal tree (spec only) produces SpecNode + 1 PhaseNode + 1 raw import."""
        nodes = self._parse(speckit_minimal_tree)
        types = [n.type for n in nodes]
        assert types.count("spec") == 1
        assert types.count("phase") == 1
        assert types.count("context") == 1
        assert types.count("constitution") == 0
        # Total = 3
        assert len(nodes) == 3

    def test_acceptance_criteria(self, speckit_project_tree: Path):
        """PhaseNodes have AcceptanceCriterion objects from checkbox items."""
        nodes = self._parse(speckit_project_tree)
        feature1 = next(n for n in nodes if n.type == "phase" and "Authentication" in n.title)
        assert len(feature1.acceptance_criteria) == 2
        descriptions = [ac.description for ac in feature1.acceptance_criteria]
        assert any("register" in d for d in descriptions)
        assert any("log in" in d for d in descriptions)

    def test_no_regression_on_empty_directory(self, tmp_path: Path):
        """parse_speckit_project returns [] when no .specify/ directory exists."""
        from ironspec.parsers.speckit import parse_speckit_project
        result = parse_speckit_project(tmp_path)
        assert result == []

    def test_spec_node_title_from_frontmatter(self, speckit_project_tree: Path):
        """SpecNode title comes from specification.md frontmatter."""
        nodes = self._parse(speckit_project_tree)
        spec_node = next(n for n in nodes if n.type == "spec")
        assert spec_node.title == "My SpecKit Project"
