"""Round-trip tests for SpecKit parser + emitter.

Tests the reusable round-trip test harness (D-10) with field-by-field diff
and warning explanation matching for SpecKit .specify/ directory format.

Covers:
- Basic round-trip mechanics on full-project fixture
- Gate 2 execution on all 5 synthetic SpecKit specs (TRIP-02, TRIP-04)
- Field preservation: goal, acceptance_criteria, constraints, principles,
  governed_by edges
"""

from __future__ import annotations

from pathlib import Path

import pytest

from ironspec.parsers import parse_speckit_project
from ironspec.emitters import emit_speckit
from ironspec.testing.round_trip import round_trip_test, RoundTripReport

FIXTURE_DIR = Path(__file__).parent / "fixtures" / "speckit"


# ---------------------------------------------------------------------------
# TestSpeckitRoundTrip: basic round-trip mechanics on full-project fixture
# ---------------------------------------------------------------------------


class TestSpeckitRoundTrip:
    """Basic round-trip mechanics using the full-project fixture."""

    def _run(self, name: str = "full-project") -> RoundTripReport:
        return round_trip_test(
            parse_fn=parse_speckit_project,
            emit_fn=emit_speckit,
            source_dir=FIXTURE_DIR / name,
        )

    def test_round_trip_returns_report(self):
        """round_trip_test() returns a RoundTripReport for SpecKit input."""
        report = self._run()
        assert isinstance(report, RoundTripReport)

    def test_round_trip_node_count_original(self):
        """RoundTripReport.node_count_original is > 0 for full-project."""
        report = self._run()
        assert report.node_count_original > 0

    def test_round_trip_node_count_preserved(self):
        """Original and round-tripped node counts are equal."""
        report = self._run()
        assert report.node_count_original == report.node_count_round_tripped

    def test_round_trip_no_unexplained_diffs(self):
        """Round-trip on full-project produces zero unexplained diffs."""
        report = self._run()
        if report.unexplained_diffs:
            for d in report.unexplained_diffs:
                print(f"  UNEXPLAINED: {d.node_id}.{d.field}: "
                      f"{repr(d.original)[:60]} -> {repr(d.round_tripped)[:60]}")
        assert report.unexplained_diffs == []

    def test_round_trip_passed(self):
        """RoundTripReport.passed is True for full-project fixture."""
        report = self._run()
        assert report.passed is True

    def test_round_trip_minimal(self):
        """Round-trip on minimal fixture (1 feature, no constitution) passes."""
        report = self._run("minimal")
        assert isinstance(report, RoundTripReport)
        assert report.node_count_original > 0
        assert report.passed is True


# ---------------------------------------------------------------------------
# TestGate2: Gate 2 execution on all 5 fixtures (TRIP-02, TRIP-04)
# ---------------------------------------------------------------------------


class TestGate2:
    """Gate 2 execution: round-trip 5 SpecKit specs with structural variety.

    Specs:
    1. full-project   -- 2 features, all 4 files, bold-titled constitution
    2. minimal        -- 1 feature, specification.md only
    3. multi-feature  -- 4 features, plain-numbered constitution, orphan tasks
    4. missing-optional -- 2 features, no constitution, no technical-plan
    5. edge-cases     -- 3 features via heuristic, h3 constraints, [X] checkboxes
    """

    def _run_roundtrip(self, source_dir: Path) -> RoundTripReport:
        return round_trip_test(
            parse_fn=parse_speckit_project,
            emit_fn=emit_speckit,
            source_dir=source_dir,
        )

    def _assert_gate2(self, report: RoundTripReport, label: str):
        assert report.node_count_original > 0, f"[{label}] No nodes parsed"
        assert report.node_count_round_tripped > 0, f"[{label}] No nodes after round-trip"
        if not report.passed:
            details = []
            for d in report.unexplained_diffs:
                details.append(
                    f"  node={d.node_id} field={d.field} "
                    f"orig={d.original!r} rt={d.round_tripped!r}"
                )
            detail_str = "\n".join(details)
            pytest.fail(
                f"[{label}] Gate 2 failed with {len(report.unexplained_diffs)} "
                f"unexplained diffs:\n{detail_str}"
            )

    def test_gate2_full_project(self):
        """Spec 1: full-project -- 2 features, all 4 .specify/ files."""
        report = self._run_roundtrip(FIXTURE_DIR / "full-project")
        self._assert_gate2(report, "full-project")
        assert report.node_count_original >= 5  # spec + constitution + 2 phases + tasks

    def test_gate2_minimal(self):
        """Spec 2: minimal -- 1 feature, specification.md only."""
        report = self._run_roundtrip(FIXTURE_DIR / "minimal")
        self._assert_gate2(report, "minimal")
        assert report.node_count_original >= 2  # spec + 1 phase

    def test_gate2_multi_feature(self):
        """Spec 3: multi-feature -- 4 features, plain-numbered constitution, orphans."""
        report = self._run_roundtrip(FIXTURE_DIR / "multi-feature")
        self._assert_gate2(report, "multi-feature")
        assert report.node_count_original >= 8  # spec + constitution + 4 phases + tasks

    def test_gate2_missing_optional(self):
        """Spec 4: missing-optional -- 2 features, no constitution or technical-plan."""
        report = self._run_roundtrip(FIXTURE_DIR / "missing-optional")
        self._assert_gate2(report, "missing-optional")
        assert report.node_count_original >= 4  # spec + 2 phases + tasks

    def test_gate2_edge_cases(self):
        """Spec 5: edge-cases -- 3 heuristic features, h3 constraints, [X] checkboxes."""
        report = self._run_roundtrip(FIXTURE_DIR / "edge-cases")
        self._assert_gate2(report, "edge-cases")
        assert report.node_count_original >= 5  # spec + constitution + 3 phases


# ---------------------------------------------------------------------------
# TestRoundTripFieldPreservation: verify specific field survival
# ---------------------------------------------------------------------------


class TestRoundTripFieldPreservation:
    """Verify that specific IR fields survive the parse -> emit -> re-parse cycle."""

    def _parse_and_roundtrip(self, name: str):
        """Return (original_nodes, round_tripped_nodes, report) for a fixture."""
        import tempfile
        source = FIXTURE_DIR / name
        original = parse_speckit_project(source)

        work = Path(tempfile.mkdtemp(prefix="ironspec-rt-preservation-"))
        emit_speckit(original, work, overwrite=True)
        round_tripped = parse_speckit_project(work)

        report = round_trip_test(
            parse_fn=parse_speckit_project,
            emit_fn=emit_speckit,
            source_dir=source,
        )
        return original, round_tripped, report

    def test_goal_preserved(self):
        """PhaseNode.goal field survives round-trip on full-project."""
        original, round_tripped, report = self._parse_and_roundtrip("full-project")

        orig_phases = {n.id: n for n in original if n.type == "phase"}
        rt_phases = {n.id: n for n in round_tripped if n.type == "phase"}

        for nid, orig_phase in orig_phases.items():
            if nid in rt_phases:
                assert orig_phase.goal == rt_phases[nid].goal, (
                    f"goal mismatch for {nid}: "
                    f"{orig_phase.goal!r} != {rt_phases[nid].goal!r}"
                )

    def test_acceptance_criteria_preserved(self):
        """PhaseNode.acceptance_criteria text survives round-trip on full-project."""
        original, round_tripped, _ = self._parse_and_roundtrip("full-project")

        orig_phases = {n.id: n for n in original if n.type == "phase"}
        rt_phases = {n.id: n for n in round_tripped if n.type == "phase"}

        for nid, orig_phase in orig_phases.items():
            if nid not in rt_phases:
                continue
            orig_ac = [c.description.strip() for c in (orig_phase.acceptance_criteria or [])]
            rt_ac = [c.description.strip() for c in (rt_phases[nid].acceptance_criteria or [])]
            assert orig_ac == rt_ac, (
                f"acceptance_criteria mismatch for {nid}: {orig_ac} != {rt_ac}"
            )

    def test_constraints_preserved(self):
        """PhaseNode.constraints from technical-plan.md survive round-trip."""
        original, round_tripped, _ = self._parse_and_roundtrip("full-project")

        orig_phases = {n.id: n for n in original if n.type == "phase"}
        rt_phases = {n.id: n for n in round_tripped if n.type == "phase"}

        for nid, orig_phase in orig_phases.items():
            if nid not in rt_phases:
                continue
            orig_c = orig_phase.constraints or []
            rt_c = rt_phases[nid].constraints or []
            assert orig_c == rt_c, (
                f"constraints mismatch for {nid}: {orig_c} != {rt_c}"
            )

    def test_constitution_principles_preserved(self):
        """ConstitutionNode.principles survive round-trip on full-project."""
        original, round_tripped, _ = self._parse_and_roundtrip("full-project")

        orig_const = next(
            (n for n in original if n.type == "constitution"), None
        )
        rt_const = next(
            (n for n in round_tripped if n.type == "constitution"), None
        )

        assert orig_const is not None, "No ConstitutionNode in original"
        assert rt_const is not None, "No ConstitutionNode after round-trip"
        assert orig_const.principles == rt_const.principles, (
            f"principles mismatch: {orig_const.principles} != {rt_const.principles}"
        )

    def test_governed_by_preserved(self):
        """PhaseNode.governed_by edges survive round-trip on full-project."""
        original, round_tripped, _ = self._parse_and_roundtrip("full-project")

        orig_phases = {n.id: n for n in original if n.type == "phase"}
        rt_phases = {n.id: n for n in round_tripped if n.type == "phase"}

        orig_const = next(
            (n for n in original if n.type == "constitution"), None
        )
        rt_const = next(
            (n for n in round_tripped if n.type == "constitution"), None
        )

        assert orig_const is not None, "No ConstitutionNode in original"
        assert rt_const is not None, "No ConstitutionNode after round-trip"

        for nid, orig_phase in orig_phases.items():
            if nid not in rt_phases:
                continue
            # governed_by should point to a ConstitutionNode
            assert orig_phase.governed_by, (
                f"Phase {nid} has no governed_by in original"
            )
            assert rt_phases[nid].governed_by, (
                f"Phase {nid} has no governed_by after round-trip"
            )
            # The constitution ID in governed_by should match (same slug-based ID)
            assert orig_phase.governed_by == rt_phases[nid].governed_by, (
                f"governed_by mismatch for {nid}: "
                f"{orig_phase.governed_by} != {rt_phases[nid].governed_by}"
            )
