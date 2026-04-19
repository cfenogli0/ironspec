"""Tests for the SpecKit emitter: emit_speckit."""

from __future__ import annotations

from pathlib import Path

import pytest

from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.constitution import ConstitutionNode
from ironspec.models.phase import PhaseNode
from ironspec.models.spec import SpecNode
from ironspec.models.task import TaskNode
from ironspec.models.warnings import AcceptanceCriterion


# ---------------------------------------------------------------------------
# Helpers: build minimal node sets directly (emitter tests must be independent
# of parser correctness per plan spec)
# ---------------------------------------------------------------------------


def _make_spec(slug: str = "test-project", title: str = "My SpecKit Project") -> SpecNode:
    return SpecNode(
        id=f"speckit-{slug}-spec",
        title=title,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="spec",
        status="in_progress",
        source_tool="native",
        acceptance_criteria=[AcceptanceCriterion(description="All features complete")],
    )


def _make_phase(
    slug: str,
    num: int,
    title: str,
    *,
    goal: str = "",
    in_scope: list[str] | None = None,
    out_of_scope: list[str] | None = None,
    constraints: list[str] | None = None,
    children: list[str] | None = None,
    criteria: list[str] | None = None,
) -> PhaseNode:
    return PhaseNode(
        id=f"speckit-{slug}-feature-{num}",
        title=title,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="phase",
        status="draft",
        source_tool="native",
        goal=goal or title,
        in_scope=in_scope or [],
        out_of_scope=out_of_scope or [],
        constraints=constraints or [],
        children=children or [],
        acceptance_criteria=[AcceptanceCriterion(description=c) for c in (criteria or [])],
        extensions={"tool": "speckit", "data": {"feature_number": num}},
    )


def _make_constitution(slug: str = "test-project", principles: list[str] | None = None) -> ConstitutionNode:
    return ConstitutionNode(
        id=f"speckit-{slug}-constitution",
        title="Project Constitution",
        schema_version=CURRENT_SCHEMA_VERSION,
        type="constitution",
        status="done",
        source_tool="native",
        principles=principles or ["Security First", "Simplicity", "Testability"],
    )


def _make_task(
    slug: str,
    feature_num: int,
    idx: int,
    title: str,
    *,
    done: bool = False,
) -> TaskNode:
    return TaskNode(
        id=f"speckit-{slug}-task-{feature_num}-{idx}",
        title=title,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="task",
        status="done" if done else "draft",
        source_tool="native",
    )


def _full_node_set(
    tmp_path: Path,
) -> tuple[list, Path]:
    """Build a full set of nodes matching the speckit_project_tree fixture."""
    slug = "my-speckit-project"

    task1 = _make_task(slug, 1, 1, "Implement registration endpoint", done=True)
    task2 = _make_task(slug, 1, 2, "Implement login endpoint", done=False)
    task3 = _make_task(slug, 2, 1, "Build stats widgets", done=True)
    task4 = _make_task(slug, 2, 2, "Wire dashboard data", done=True)

    phase1 = _make_phase(
        slug,
        1,
        "User Authentication",
        goal="Users must be able to register and log in securely.",
        in_scope=["Registration form", "Login endpoint"],
        out_of_scope=["Social login"],
        constraints=["Python 3.11+ required", "No external auth services", "Must pass CI before merge"],
        children=[task1.id, task2.id],
        criteria=["User can register with email and password", "User can log in and receive a session token"],
    )

    phase2 = _make_phase(
        slug,
        2,
        "Dashboard",
        goal="Users can view a personalized dashboard after login.",
        in_scope=["Stats widgets"],
        out_of_scope=["Real-time updates"],
        children=[task3.id, task4.id],
        criteria=["Dashboard displays user stats"],
    )

    constitution = _make_constitution(
        slug,
        principles=["**Security First**: All endpoints must be authenticated.",
                    "**Simplicity**: Prefer simple solutions over clever ones.",
                    "**Testability**: Every feature must have automated tests."],
    )

    spec = _make_spec(slug)
    spec.children = [phase1.id, phase2.id, constitution.id]

    nodes = [spec, phase1, phase2, constitution, task1, task2, task3, task4]
    return nodes, tmp_path


# ---------------------------------------------------------------------------
# TestEmitSpeckit
# ---------------------------------------------------------------------------


class TestEmitSpeckit:
    """End-to-end emitter tests for emit_speckit."""

    def test_emit_creates_specify_dir(self, tmp_path: Path):
        """emit_speckit creates .specify/ directory at output_path."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        result = emit_speckit(nodes, out)

        assert result.success is True
        assert (out / ".specify").is_dir()

    def test_emit_creates_all_files(self, tmp_path: Path):
        """specification.md, constitution.md, technical-plan.md, tasks.md all present."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        specify = out / ".specify"
        assert (specify / "specification.md").is_file()
        assert (specify / "constitution.md").is_file()
        assert (specify / "technical-plan.md").is_file()
        assert (specify / "tasks.md").is_file()

    def test_specification_has_features(self, tmp_path: Path):
        """specification.md contains ## Feature 1: User Authentication and ## Feature 2: Dashboard."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        content = (out / ".specify" / "specification.md").read_text(encoding="utf-8")
        assert "## Feature 1: User Authentication" in content
        assert "## Feature 2: Dashboard" in content

    def test_specification_has_acceptance_criteria(self, tmp_path: Path):
        """specification.md contains ### Acceptance Criteria sections with - [ ] items."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        content = (out / ".specify" / "specification.md").read_text(encoding="utf-8")
        assert "### Acceptance Criteria" in content
        assert "- [ ]" in content

    def test_constitution_has_principles(self, tmp_path: Path):
        """constitution.md contains numbered principles (1., 2., 3.)."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        content = (out / ".specify" / "constitution.md").read_text(encoding="utf-8")
        assert "1. " in content
        assert "2. " in content
        assert "3. " in content

    def test_tasks_has_checkboxes(self, tmp_path: Path):
        """tasks.md contains - [x] and - [ ] items."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        content = (out / ".specify" / "tasks.md").read_text(encoding="utf-8")
        assert "- [x]" in content
        assert "- [ ]" in content

    def test_tasks_grouped_by_feature(self, tmp_path: Path):
        """tasks.md contains ## Feature 1: and ## Feature 2: headings."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        content = (out / ".specify" / "tasks.md").read_text(encoding="utf-8")
        assert "## Feature 1:" in content
        assert "## Feature 2:" in content

    def test_technical_plan_has_constraints(self, tmp_path: Path):
        """technical-plan.md contains ## Constraints with bullet items."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        content = (out / ".specify" / "technical-plan.md").read_text(encoding="utf-8")
        assert "## Constraints" in content
        assert "- " in content

    def test_provenance_footer(self, tmp_path: Path):
        """Every emitted file ends with *IronSpec Provenance: line."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        specify = out / ".specify"
        for filename in ["specification.md", "constitution.md", "technical-plan.md", "tasks.md"]:
            content = (specify / filename).read_text(encoding="utf-8")
            assert "*IronSpec Provenance:" in content, f"Missing provenance in {filename}"

    def test_emit_05_read_only(self, tmp_path: Path):
        """After emit, original nodes are unmodified (EMIT-05 deep copy)."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        original_ids = [n.id for n in nodes]

        emit_speckit(nodes, out)

        after_ids = [n.id for n in nodes]
        assert original_ids == after_ids

    def test_emit_minimal(self, tmp_path: Path):
        """emit from SpecNode + 1 PhaseNode (no constitution, no tasks) produces specification.md."""
        from ironspec.emitters import emit_speckit

        phase = _make_phase("minimal", 1, "Core Feature", goal="The core feature.")
        spec = _make_spec("minimal", title="Minimal Project")
        spec.children = [phase.id]

        result = emit_speckit([spec, phase], tmp_path)

        assert result.success is True
        specify = tmp_path / ".specify"
        assert (specify / "specification.md").is_file()
        # No constitution or tasks
        assert not (specify / "constitution.md").is_file()
        assert not (specify / "tasks.md").is_file()

    def test_emit_overwrite(self, tmp_path: Path):
        """overwrite=True removes existing .specify/ and recreates."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        # First emit
        emit_speckit(nodes, out)
        # Second emit with overwrite=True -- should not raise
        result = emit_speckit(nodes, out, overwrite=True)
        assert result.success is True
        assert (out / ".specify" / "specification.md").is_file()

    def test_emit_existing_raises(self, tmp_path: Path):
        """overwrite=False with existing .specify/ raises FileExistsError."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        emit_speckit(nodes, out)

        with pytest.raises(FileExistsError):
            emit_speckit(nodes, out, overwrite=False)

    def test_no_spec_node_returns_failure(self, tmp_path: Path):
        """emit_speckit with no SpecNode returns EmitResult(success=False)."""
        from ironspec.emitters import emit_speckit

        phase = _make_phase("orphan", 1, "Orphan Phase")
        result = emit_speckit([phase], tmp_path)

        assert result.success is False
        assert any("no_spec_node" in w.code for w in result.warnings)

    def test_output_files_list(self, tmp_path: Path):
        """EmitResult.output_files lists all emitted file paths."""
        from ironspec.emitters import emit_speckit

        nodes, out = _full_node_set(tmp_path)
        result = emit_speckit(nodes, out)

        assert len(result.output_files) == 4
        filenames = [Path(f).name for f in result.output_files]
        assert "specification.md" in filenames
        assert "constitution.md" in filenames
        assert "technical-plan.md" in filenames
        assert "tasks.md" in filenames
