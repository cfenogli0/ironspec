"""Round-trip tests for GSD parser+emitter.

Tests the reusable round-trip test harness (D-10) with field-by-field diff
and warning explanation matching. Covers unit tests for dataclasses, compare_nodes,
integration tests with GSD parser/emitter, and Gate 2 execution on 5 specs.
"""

from __future__ import annotations

import shutil
from datetime import datetime, timezone
from pathlib import Path

import pytest

from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    ContextNode,
    PhaseNode,
    PlanNode,
    SpecNode,
    TaskNode,
)
from ironspec.models.warnings import AcceptanceCriterion, ParseWarning
from ironspec.testing.round_trip import (
    FieldDiff,
    RoundTripReport,
    compare_nodes,
    round_trip_test,
)


# ---------------------------------------------------------------------------
# TestRoundTripReport: dataclass instantiation and passed logic
# ---------------------------------------------------------------------------


class TestRoundTripReport:
    """Test RoundTripReport dataclass."""

    def test_instantiation(self):
        """RoundTripReport can be instantiated with required fields."""
        report = RoundTripReport(
            source_dir="/tmp/test",
            node_count_original=5,
            node_count_round_tripped=5,
        )
        assert report.source_dir == "/tmp/test"
        assert report.node_count_original == 5
        assert report.diffs == []
        assert report.unexplained_diffs == []
        assert report.passed is False  # default

    def test_passed_true_no_unexplained(self):
        """passed is True when unexplained_diffs is empty."""
        report = RoundTripReport(
            source_dir="/tmp/test",
            node_count_original=3,
            node_count_round_tripped=3,
            diffs=[],
            unexplained_diffs=[],
            passed=True,
        )
        assert report.passed is True

    def test_passed_false_with_unexplained(self):
        """passed is False when unexplained_diffs is non-empty."""
        diff = FieldDiff(
            node_id="n1", field="goal",
            original="a", round_tripped="b",
        )
        report = RoundTripReport(
            source_dir="/tmp/test",
            node_count_original=3,
            node_count_round_tripped=3,
            diffs=[diff],
            unexplained_diffs=[diff],
            passed=False,
        )
        assert report.passed is False


# ---------------------------------------------------------------------------
# TestFieldDiff: dataclass basics
# ---------------------------------------------------------------------------


class TestFieldDiff:
    """Test FieldDiff dataclass."""

    def test_instantiation(self):
        """FieldDiff can be created with all fields."""
        fd = FieldDiff(
            node_id="test-node",
            field="goal",
            original="old",
            round_tripped="new",
            explained_by="gsd.some_warning",
        )
        assert fd.node_id == "test-node"
        assert fd.explained_by == "gsd.some_warning"

    def test_default_explained_by_none(self):
        """explained_by defaults to None."""
        fd = FieldDiff(
            node_id="n1", field="title",
            original="a", round_tripped="b",
        )
        assert fd.explained_by is None


# ---------------------------------------------------------------------------
# TestCompareNodes: field-by-field diff logic
# ---------------------------------------------------------------------------


class TestCompareNodes:
    """Test compare_nodes() field-level diffing."""

    def _make_spec(self, **overrides):
        """Helper to build a SpecNode with defaults."""
        defaults = dict(
            id="test-spec",
            title="Test",
            schema_version=CURRENT_SCHEMA_VERSION,
            type="spec",
            status="draft",
            goal="Test goal",
            source_tool="native",
            acceptance_criteria=[
                AcceptanceCriterion(description="criterion", verifiable=True)
            ],
        )
        defaults.update(overrides)
        return SpecNode(**defaults)

    def _make_phase(self, **overrides):
        """Helper to build a PhaseNode with defaults."""
        defaults = dict(
            id="test-phase",
            title="Test Phase",
            schema_version=CURRENT_SCHEMA_VERSION,
            type="phase",
            status="draft",
            source_tool="native",
        )
        defaults.update(overrides)
        return PhaseNode(**defaults)

    def test_identical_nodes_no_diffs(self):
        """Identical nodes produce no diffs."""
        n1 = self._make_spec()
        n2 = self._make_spec()
        diffs = compare_nodes([n1], [n2])
        assert diffs == []

    def test_differing_field_detected(self):
        """A changed field is detected as a diff."""
        n1 = self._make_spec(goal="original goal")
        n2 = self._make_spec(goal="changed goal")
        diffs = compare_nodes([n1], [n2])
        assert len(diffs) >= 1
        goal_diffs = [d for d in diffs if d.field == "goal"]
        assert len(goal_diffs) == 1
        assert goal_diffs[0].original == "original goal"
        assert goal_diffs[0].round_tripped == "changed goal"

    def test_metadata_fields_excluded(self):
        """Metadata fields (imported_at, emit_targets, last_validated) are excluded."""
        now = datetime.now(timezone.utc)
        n1 = self._make_spec(imported_at=now)
        n2 = self._make_spec(imported_at=None)
        diffs = compare_nodes([n1], [n2])
        metadata_diffs = [d for d in diffs if d.field in ("imported_at", "emit_targets", "last_validated")]
        assert metadata_diffs == []

    def test_parse_warnings_excluded(self):
        """parse_warnings and emit_warnings fields are excluded from diff comparison."""
        n1 = self._make_spec(
            parse_warnings=[{"code": "test", "field": "x", "message": "m"}]
        )
        n2 = self._make_spec(parse_warnings=[])
        diffs = compare_nodes([n1], [n2])
        pw_diffs = [d for d in diffs if d.field in ("parse_warnings", "emit_warnings")]
        assert pw_diffs == []

    def test_missing_node_detected(self):
        """A node in original but not round-tripped is detected."""
        n1 = self._make_spec(id="exists")
        diffs = compare_nodes([n1], [])
        assert len(diffs) == 1
        assert diffs[0].field == "(node)"
        assert diffs[0].original == "exists"
        assert diffs[0].round_tripped == "missing"

    def test_extra_node_detected(self):
        """A node in round-tripped but not original is detected."""
        n1 = self._make_spec(id="extra")
        diffs = compare_nodes([], [n1])
        assert len(diffs) == 1
        assert diffs[0].field == "(node)"
        assert diffs[0].original == "missing"
        assert diffs[0].round_tripped == "exists"

    def test_warning_explanation_matching(self):
        """A diff explained by a parse_warning has explained_by populated."""
        n1 = self._make_phase(
            id="phase-1",
            goal="original",
            parse_warnings=[{
                "code": "gsd.goal_truncated",
                "field": "goal",
                "severity": "info",
                "message": "Goal was truncated",
            }],
        )
        n2 = self._make_phase(id="phase-1", goal="changed")
        diffs = compare_nodes([n1], [n2])
        goal_diffs = [d for d in diffs if d.field == "goal"]
        assert len(goal_diffs) == 1
        assert goal_diffs[0].explained_by is not None


# ---------------------------------------------------------------------------
# TestGsdRoundTrip: integration with parser/emitter on fixtures
# ---------------------------------------------------------------------------


class TestGsdRoundTrip:
    """Test round_trip_test with GSD parser/emitter on fixture."""

    def test_round_trip_returns_report(self, gsd_project_tree: Path):
        """round_trip_test() returns a RoundTripReport."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=gsd_project_tree,
        )
        assert isinstance(report, RoundTripReport)
        assert report.node_count_original > 0
        assert report.node_count_round_tripped > 0

    def test_round_trip_node_counts(self, gsd_project_tree: Path):
        """Original and round-tripped node counts are reasonable."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=gsd_project_tree,
        )
        # The round-tripped count may differ from original (raw imports
        # are filtered), but both should be > 0
        assert report.node_count_original > 0
        assert report.node_count_round_tripped > 0

    def test_round_trip_all_diffs_explained(self, gsd_project_tree: Path):
        """All diffs on fixture should be explained or zero."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=gsd_project_tree,
        )
        # Report unexplained diffs for debugging
        for d in report.unexplained_diffs:
            print(f"  UNEXPLAINED: {d.node_id}.{d.field}: {d.original!r} -> {d.round_tripped!r}")
        assert report.passed, (
            f"{len(report.unexplained_diffs)} unexplained diffs found"
        )


# ---------------------------------------------------------------------------
# TestGsdRoundTripIntegration: real project round-trip
# ---------------------------------------------------------------------------


class TestGsdRoundTripIntegration:
    """Test round_trip_test on this project's actual .planning/ directory."""

    def test_real_project_roundtrip(self):
        """Round-trip on this project's .planning/ produces a report."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        project_root = Path(__file__).resolve().parent.parent
        if not (project_root / ".planning" / "ROADMAP.md").exists():
            pytest.skip("Project .planning/ not available")

        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=project_root,
        )
        assert isinstance(report, RoundTripReport)
        assert report.node_count_original > 10  # Should have many nodes

    def test_real_project_passed(self):
        """Round-trip on this project's .planning/ returns passed=True.

        After all bug fixes (Bug 1-6 from 03-GAPS.md), the round-trip
        should produce zero unexplained diffs.
        """
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        project_root = Path(__file__).resolve().parent.parent
        if not (project_root / ".planning" / "ROADMAP.md").exists():
            pytest.skip("Project .planning/ not available")

        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=project_root,
        )
        if not report.passed:
            for d in report.unexplained_diffs:
                print(f"  UNEXPLAINED: {d.node_id}.{d.field}: {repr(d.original)[:60]} -> {repr(d.round_tripped)[:60]}")
        assert report.passed, (
            f"Round-trip failed with {len(report.unexplained_diffs)} unexplained diffs"
        )


# ---------------------------------------------------------------------------
# Synthetic GSD spec fixtures for Gate 2 variety
# ---------------------------------------------------------------------------


class TestPerPlanSummaryPreserved:
    """Test that per-plan SUMMARY files are preserved (not aggregated)."""

    def test_per_plan_summaries_emit_separate_files(self, tmp_path: Path):
        """Emitter writes 01-01-SUMMARY.md and 01-02-SUMMARY.md, not one 01-SUMMARY.md."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        # Build a fixture with 2 per-plan summaries
        planning = (tmp_path / "source" / ".planning")
        planning.mkdir(parents=True)
        (planning / "ROADMAP.md").write_text(
            "# Summary Test\n\n## Phases\n\n"
            "- [x] **Phase 1: Done** - Completed\n\n"
            "## Phase Details\n\n### Phase 1: Done\n\n**Goal** Test summaries\n",
        )
        p1 = planning / "phases" / "01-done"
        p1.mkdir(parents=True)
        (p1 / "01-01-PLAN.md").write_text(
            "---\nphase: 01-done\nplan: 01\ntype: execute\nwave: 1\n"
            "depends_on: []\nautonomous: true\n---\n\n"
            "<objective>\nPlan 1.\n</objective>\n\n"
            "<tasks>\n<task type=\"auto\">\n  <name>Task 1</name>\n"
            "  <action>Do thing.</action>\n  <done>Done.</done>\n</task>\n</tasks>\n",
        )
        (p1 / "01-02-PLAN.md").write_text(
            "---\nphase: 01-done\nplan: 02\ntype: execute\nwave: 2\n"
            "depends_on: []\nautonomous: true\n---\n\n"
            "<objective>\nPlan 2.\n</objective>\n\n"
            "<tasks>\n<task type=\"auto\">\n  <name>Task 1</name>\n"
            "  <action>Do other thing.</action>\n  <done>Done.</done>\n</task>\n</tasks>\n",
        )
        (p1 / "01-01-SUMMARY.md").write_text(
            "---\ntitle: Plan 1 Summary\n---\n\nSummary of plan 1.\n",
        )
        (p1 / "01-02-SUMMARY.md").write_text(
            "---\ntitle: Plan 2 Summary\n---\n\nSummary of plan 2.\n",
        )

        source = tmp_path / "source"
        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=source,
        )
        # Both summary nodes should round-trip (no missing nodes)
        missing_summaries = [
            d for d in report.unexplained_diffs
            if d.field == "(node)" and "SUMMARY" in d.node_id and d.round_tripped == "missing"
        ]
        assert len(missing_summaries) == 0, (
            f"Per-plan SUMMARY nodes lost: {[d.node_id for d in missing_summaries]}"
        )


class TestTaskGoalEmpty:
    """Test that TaskNode.goal stays empty after round-trip."""

    def test_task_goal_empty_after_roundtrip(self, tmp_path: Path):
        """TaskNode with goal='' round-trips to goal='' (not goal=title)."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        planning = (tmp_path / "source" / ".planning")
        planning.mkdir(parents=True)
        (planning / "ROADMAP.md").write_text(
            "# Goal Test\n\n## Phases\n\n"
            "- [ ] **Phase 1: Test** - Test goal\n\n"
            "## Phase Details\n\n### Phase 1: Test\n\n**Goal** Test\n",
        )
        p1 = planning / "phases" / "01-test"
        p1.mkdir(parents=True)
        (p1 / "01-01-PLAN.md").write_text(
            "---\nphase: 01-test\nplan: 01\ntype: execute\nwave: 1\n"
            "depends_on: []\nautonomous: true\n---\n\n"
            "<objective>\nTest objective.\n</objective>\n\n"
            "<tasks>\n<task type=\"auto\">\n  <name>Task 1: Do something</name>\n"
            "  <action>Implement it.</action>\n  <done>Done.</done>\n</task>\n</tasks>\n",
        )

        source = tmp_path / "source"
        report = round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=source,
        )
        # No goal diffs on task nodes
        goal_diffs = [
            d for d in report.unexplained_diffs
            if d.field == "goal" and "task" in d.node_id
        ]
        assert len(goal_diffs) == 0, (
            f"Task goal diffs found: {[(d.node_id, d.original, d.round_tripped) for d in goal_diffs]}"
        )


def _build_synthetic_decimal_phases(base: Path) -> Path:
    """Synthetic spec with decimal phases (03.1, 03.2) and multiple plans."""
    planning = base / ".planning"
    planning.mkdir(parents=True)

    (planning / "ROADMAP.md").write_text(
        "# Decimal Phase Project\n\n"
        "## Overview\n\nA project with decimal sub-phases.\n\n"
        "## Phases\n\n"
        "- [x] **Phase 1: Base** - Foundation work\n"
        "- [ ] **Phase 2: Extend** - Extensions\n"
        "- [ ] **Phase 2.1: Sub-extend** - Sub-phase\n\n"
        "## Phase Details\n\n"
        "### Phase 1: Base\n\n"
        "**Goal** Build base layer\n"
        "**Success Criteria**\n"
        "  1. Base works\n\n"
        "### Phase 2: Extend\n\n"
        "**Goal** Extend features\n\n"
        "### Phase 2.1: Sub-extend\n\n"
        "**Goal** Sub-phase extension\n",
        encoding="utf-8",
    )

    phases_dir = planning / "phases"

    # Phase 1 with one plan
    p1 = phases_dir / "01-base"
    p1.mkdir(parents=True)
    (p1 / "01-01-PLAN.md").write_text(
        "---\nphase: 01-base\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n---\n\n"
        "<objective>\nBuild the base.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Setup</name>\n"
        "  <action>Set up the base project.</action>\n"
        "  <done>Base setup done.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )

    # Phase 2 with two plans
    p2 = phases_dir / "02-extend"
    p2.mkdir(parents=True)
    (p2 / "02-01-PLAN.md").write_text(
        "---\nphase: 02-extend\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n---\n\n"
        "<objective>\nFirst extension plan.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Extend A</name>\n"
        "  <action>Add feature A.</action>\n"
        "  <done>Feature A done.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )
    (p2 / "02-02-PLAN.md").write_text(
        "---\nphase: 02-extend\nplan: 02\ntype: execute\nwave: 2\n"
        'depends_on: ["02-01"]\nautonomous: false\n---\n\n'
        "<objective>\nSecond extension plan.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Extend B</name>\n"
        "  <action>Add feature B.</action>\n"
        "  <done>Feature B done.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )

    # Phase 2.1 (decimal) with one plan
    p2_1 = phases_dir / "02.1-sub-extend"
    p2_1.mkdir(parents=True)
    (p2_1 / "02.1-01-PLAN.md").write_text(
        "---\nphase: 02.1-sub-extend\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n---\n\n"
        "<objective>\nSub-phase extension.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Sub-extend</name>\n"
        "  <action>Extend the sub-phase.</action>\n"
        "  <done>Sub-extension done.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )

    return base


def _build_synthetic_auxiliary_rich(base: Path) -> Path:
    """Synthetic spec with many auxiliary files (CONTEXT, RESEARCH, SUMMARY)."""
    planning = base / ".planning"
    planning.mkdir(parents=True)

    (planning / "ROADMAP.md").write_text(
        "# Auxiliary-Rich Project\n\n"
        "## Overview\n\nProject with many auxiliary files per phase.\n\n"
        "## Phases\n\n"
        "- [x] **Phase 1: Complete** - Fully done phase\n\n"
        "## Phase Details\n\n"
        "### Phase 1: Complete\n\n"
        "**Goal** Complete phase with all artifact types\n"
        "**Success Criteria**\n"
        "  1. All artifacts present\n",
        encoding="utf-8",
    )

    p1 = planning / "phases" / "01-complete"
    p1.mkdir(parents=True)

    (p1 / "01-01-PLAN.md").write_text(
        "---\nphase: 01-complete\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n"
        "requirements: [AUX-01]\n---\n\n"
        "<objective>\nComplete the phase.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Deliver</name>\n"
        "  <action>Deliver all artifacts.</action>\n"
        "  <acceptance_criteria>\n"
        "    - All files present\n"
        "  </acceptance_criteria>\n"
        "  <done>Delivered.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )
    (p1 / "01-CONTEXT.md").write_text(
        "---\ntitle: Phase 1 Context\n---\n\nContext for the complete phase.\n",
        encoding="utf-8",
    )
    (p1 / "01-RESEARCH.md").write_text(
        "---\ntitle: Phase 1 Research\ndomain: testing\n---\n\nResearch findings.\n",
        encoding="utf-8",
    )
    (p1 / "01-SUMMARY.md").write_text(
        "---\ntitle: Phase 1 Summary\n---\n\nPhase 1 completed successfully.\n",
        encoding="utf-8",
    )

    return base


def _build_synthetic_minimal(base: Path) -> Path:
    """Minimal synthetic spec: ROADMAP + one phase + one plan, no extras."""
    planning = base / ".planning"
    planning.mkdir(parents=True)

    (planning / "ROADMAP.md").write_text(
        "# Minimal Spec\n\n"
        "## Phases\n\n"
        "- [ ] **Phase 1: Only** - Single phase\n\n"
        "## Phase Details\n\n"
        "### Phase 1: Only\n\n"
        "**Goal** Just one phase\n",
        encoding="utf-8",
    )

    p1 = planning / "phases" / "01-only"
    p1.mkdir(parents=True)
    (p1 / "01-01-PLAN.md").write_text(
        "---\nphase: 01-only\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n---\n\n"
        "<objective>\nDo the only thing.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Do it</name>\n"
        "  <action>Execute the single task.</action>\n"
        "  <done>Done.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )

    return base


# ---------------------------------------------------------------------------
# TestGate2: Round-trip on 5 GSD specs (D-13)
# ---------------------------------------------------------------------------


class TestGate2:
    """Gate 2 execution: round-trip 5 GSD specs with structural variety.

    Specs:
    1. This project's .planning/ (real, 3 phases, 13 plans)
    2. milestone-v1.0 (real, 3 phases with full artifacts)
    3. claude-web-import (real, 5 phases incl. decimal 999.1, 12 plans)
    4. Synthetic: decimal phases (2.1) + multiple plans per phase
    5. Synthetic: minimal (one phase, one plan, no extras)
    """

    def _run_roundtrip(self, source_dir: Path) -> RoundTripReport:
        """Helper to run round-trip test on a source directory."""
        from ironspec.emitters import emit_gsd
        from ironspec.parsers import parse_gsd_project

        return round_trip_test(
            parse_fn=parse_gsd_project,
            emit_fn=emit_gsd,
            source_dir=source_dir,
        )

    def _assert_gate2(self, report: RoundTripReport, label: str):
        """Gate 2 assertion: report.passed must be True (zero unexplained diffs)."""
        assert report.node_count_original > 0, f"[{label}] No nodes parsed"
        assert report.node_count_round_tripped > 0, f"[{label}] No nodes after round-trip"
        if not report.passed:
            for d in report.unexplained_diffs:
                print(f"  [{label}] UNEXPLAINED: {d.node_id}.{d.field}: {repr(d.original)[:60]} -> {repr(d.round_tripped)[:60]}")
        assert report.passed, (
            f"[{label}] Gate 2 failed: {len(report.unexplained_diffs)} unexplained diffs"
        )

    def test_gate2_spec1_this_project(self):
        """Spec 1: This project's .planning/ (real GSD spec)."""
        project_root = Path(__file__).resolve().parent.parent
        if not (project_root / ".planning" / "ROADMAP.md").exists():
            pytest.skip("Project .planning/ not available")

        report = self._run_roundtrip(project_root)
        self._assert_gate2(report, "this-project")
        print(f"  Spec 1: {report.node_count_original} nodes, "
              f"{len(report.diffs)} diffs, {len(report.unexplained_diffs)} unexplained")

    def test_gate2_spec2_milestone_v10(self):
        """Spec 2: milestone-v1.0 (real GSD spec from worktree)."""
        milestone_root = Path.home() / "Dev/ironspec/gsd-phase-03-gsd-parser-emitter/milestone-v1.0"
        if not (milestone_root / "ROADMAP.md").exists():
            pytest.skip("milestone-v1.0 not available")

        # milestone-v1.0 has ROADMAP.md and phases/ at root level (not under .planning/)
        # We need to wrap it in a .planning/ structure for the parser
        import tempfile
        work = Path(tempfile.mkdtemp(prefix="gate2-ms-"))
        planning = work / ".planning"
        planning.mkdir()
        # Symlink the contents
        shutil.copytree(milestone_root, planning, dirs_exist_ok=True)

        report = self._run_roundtrip(work)
        self._assert_gate2(report, "milestone-v1.0")
        print(f"  Spec 2: {report.node_count_original} nodes, "
              f"{len(report.diffs)} diffs, {len(report.unexplained_diffs)} unexplained")

    def test_gate2_spec3_claude_web_import(self):
        """Spec 3: claude-web-import (real, 5 phases incl. decimal 999.1, 12 plans)."""
        cwi_root = Path.home() / "Dev/vaults/personal/projects/claude-web-import"
        if not (cwi_root / ".planning" / "ROADMAP.md").exists():
            pytest.skip("claude-web-import .planning/ not available")

        report = self._run_roundtrip(cwi_root)
        self._assert_gate2(report, "claude-web-import")
        # Real project with 5 phases including decimal phase 999.1
        assert report.node_count_original >= 10, "Should have spec + 5 phases + plans + tasks"
        print(f"  Spec 3: {report.node_count_original} nodes, "
              f"{len(report.diffs)} diffs, {len(report.unexplained_diffs)} unexplained")

    def test_gate2_spec4_decimal_phases(self, tmp_path: Path):
        """Spec 4: Synthetic with decimal phases (2.1) and varying plan counts."""
        source = _build_synthetic_decimal_phases(tmp_path / "decimal")
        report = self._run_roundtrip(source)
        self._assert_gate2(report, "decimal-phases")
        # Decimal phase should parse and round-trip
        assert report.node_count_original >= 6, "Should have spec + phases + plans + tasks"
        print(f"  Spec 4: {report.node_count_original} nodes, "
              f"{len(report.diffs)} diffs, {len(report.unexplained_diffs)} unexplained")

    def test_gate2_spec5_minimal(self, tmp_path: Path):
        """Spec 5: Synthetic minimal (one phase, one plan, no extras)."""
        source = _build_synthetic_minimal(tmp_path / "minimal")
        report = self._run_roundtrip(source)
        self._assert_gate2(report, "minimal")
        # Minimal spec should round-trip cleanly
        assert report.node_count_original >= 3, "Should have spec + phase + plan + task"
        print(f"  Spec 5: {report.node_count_original} nodes, "
              f"{len(report.diffs)} diffs, {len(report.unexplained_diffs)} unexplained")
