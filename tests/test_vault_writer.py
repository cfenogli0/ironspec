"""Integration tests for write_to_vault: routing, wikilinks, stubs, idempotency, warning reports."""

from __future__ import annotations

import glob
from pathlib import Path

import pytest

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models import SpecNode, ConstitutionNode, ContextNode
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.warnings import AcceptanceCriterion
from ironspec.vault.writer import VaultWriteResult, write_to_vault


# ---------------------------------------------------------------------------
# Test node factories
# ---------------------------------------------------------------------------


def _make_spec_node(**kwargs) -> SpecNode:
    defaults = {
        "id": "test-spec-001",
        "title": "Test Spec",
        "schema_version": CURRENT_SCHEMA_VERSION,
        "type": "spec",
        "status": "draft",
        "goal": "Test goal",
        "source_tool": "native",
        "acceptance_criteria": [AcceptanceCriterion(description="works", verifiable=True)],
    }
    defaults.update(kwargs)
    return SpecNode(**defaults)


def _make_constitution_node(**kwargs) -> ConstitutionNode:
    defaults = {
        "id": "test-constitution",
        "title": "Test Constitution",
        "schema_version": CURRENT_SCHEMA_VERSION,
        "type": "constitution",
        "status": "done",
        "source_tool": "native",
        "principles": ["Principle one", "Principle two"],
    }
    defaults.update(kwargs)
    return ConstitutionNode(**defaults)


def _make_raw_import(**kwargs) -> ContextNode:
    defaults = {
        "id": "raw-test-import-001",
        "title": "Raw Import",
        "schema_version": CURRENT_SCHEMA_VERSION,
        "type": "context",
        "status": "done",
        "source_tool": "native",
        "extensions": {"tool": "gsd", "data": {"raw_import": True}},
    }
    defaults.update(kwargs)
    return ContextNode(**defaults)


# ---------------------------------------------------------------------------
# Test classes
# ---------------------------------------------------------------------------


class TestNodeRouting:
    """Tests 1-3: write_to_vault routes each node type to the correct vault path."""

    def test_spec_node_routes_to_project_root(self, tmp_path: Path) -> None:
        """SpecNode routes to specs/{project}/{id}.md."""
        node = _make_spec_node()
        result = write_to_vault([node], tmp_path, "myproject")

        expected = tmp_path / "specs" / "myproject" / "test-spec-001.md"
        assert expected.exists(), f"Expected {expected} to exist"
        assert str(expected) in result.files_written

    def test_constitution_node_routes_to_constitutions_subdir(self, tmp_path: Path) -> None:
        """ConstitutionNode routes to specs/{project}/constitutions/{id}.md."""
        node = _make_constitution_node()
        result = write_to_vault([node], tmp_path, "myproject")

        expected = tmp_path / "specs" / "myproject" / "constitutions" / "test-constitution.md"
        assert expected.exists(), f"Expected {expected} to exist"
        assert str(expected) in result.files_written

    def test_raw_import_context_routes_to_imports_raw_subdir(self, tmp_path: Path) -> None:
        """Raw import ContextNode routes to specs/{project}/imports/raw/{id}.md."""
        node = _make_raw_import()
        result = write_to_vault([node], tmp_path, "myproject")

        expected = tmp_path / "specs" / "myproject" / "imports" / "raw" / "raw-test-import-001.md"
        assert expected.exists(), f"Expected {expected} to exist"
        assert str(expected) in result.files_written


class TestWikilinks:
    """Tests 4-6: relationship edges appear in both frontmatter arrays and [[wikilink]] body."""

    def test_depends_on_in_frontmatter_and_body(self, tmp_path: Path) -> None:
        """depends_on appears as frontmatter array AND [[wikilink]] in body."""
        node = _make_spec_node(
            id="node-with-deps",
            depends_on=["dep-001"],
        )
        write_to_vault([node], tmp_path, "proj")

        out = tmp_path / "specs" / "proj" / "node-with-deps.md"
        fm, body = read_frontmatter(out)

        assert "dep-001" in fm.get("depends_on", []), "dep-001 missing from frontmatter depends_on"
        assert "[[dep-001]]" in body, f"[[dep-001]] not found in body: {body!r}"

    def test_derived_from_as_wikilink_in_body(self, tmp_path: Path) -> None:
        """derived_from renders as [[wikilink]] in body relationships section."""
        raw_import = _make_raw_import(id="raw-src-001")
        node = _make_spec_node(
            id="node-derived",
            source_tool="gsd",
            derived_from="raw-src-001",
        )
        write_to_vault([raw_import, node], tmp_path, "proj")

        out = tmp_path / "specs" / "proj" / "node-derived.md"
        _, body = read_frontmatter(out)
        assert "[[raw-src-001]]" in body, f"[[raw-src-001]] not found in body: {body!r}"

    def test_governed_by_as_wikilink_in_body(self, tmp_path: Path) -> None:
        """governed_by renders as [[wikilink]] in body relationships section."""
        constitution = _make_constitution_node(id="const-001")
        node = _make_spec_node(
            id="node-governed",
            governed_by=["const-001"],
        )
        write_to_vault([constitution, node], tmp_path, "proj")

        out = tmp_path / "specs" / "proj" / "node-governed.md"
        fm, body = read_frontmatter(out)

        assert "const-001" in fm.get("governed_by", []), "const-001 missing from frontmatter governed_by"
        assert "[[const-001]]" in body, f"[[const-001]] not found in body: {body!r}"


class TestStubGeneration:
    """Tests 7-8: stubs are generated for missing dependency targets."""

    def test_stub_created_for_missing_depends_on(self, tmp_path: Path) -> None:
        """write_to_vault generates a stub for a depends_on target not in the node list."""
        node = _make_spec_node(
            id="node-with-missing-dep",
            depends_on=["missing-dep-999"],
        )
        result = write_to_vault([node], tmp_path, "proj")

        stub_path = tmp_path / "specs" / "proj" / "missing-dep-999.md"
        assert stub_path.exists(), f"Stub not created at {stub_path}"
        assert str(stub_path) in result.stubs_created

    def test_stub_has_correct_frontmatter(self, tmp_path: Path) -> None:
        """Stub has status=stub, title=[Stub] {id}, type=spec."""
        node = _make_spec_node(
            id="node-refs-missing",
            depends_on=["missing-dep-abc"],
        )
        write_to_vault([node], tmp_path, "proj")

        stub_path = tmp_path / "specs" / "proj" / "missing-dep-abc.md"
        fm, body = read_frontmatter(stub_path)

        assert fm.get("status") == "stub", f"Expected status=stub, got {fm.get('status')!r}"
        assert fm.get("title") == "[Stub] missing-dep-abc", f"Unexpected title: {fm.get('title')!r}"
        assert fm.get("id") == "missing-dep-abc"
        assert "not been imported yet" in body, f"Expected stub body text, got: {body!r}"

    def test_no_stub_for_present_node(self, tmp_path: Path) -> None:
        """No stub is created when the dependency target is present in the node list."""
        dep = _make_spec_node(id="present-dep", title="Present Dep")
        node = _make_spec_node(
            id="node-with-present-dep",
            depends_on=["present-dep"],
        )
        result = write_to_vault([dep, node], tmp_path, "proj")

        assert result.stubs_created == [], f"Unexpected stubs: {result.stubs_created}"


class TestIdempotency:
    """Tests 9-10: write_to_vault skips unchanged files, overwrites changed files."""

    def test_second_write_skips_unchanged_file(self, tmp_path: Path) -> None:
        """Writing the same node twice skips on the second call."""
        node = _make_spec_node()

        result1 = write_to_vault([node], tmp_path, "proj")
        result2 = write_to_vault([node], tmp_path, "proj")

        expected = str(tmp_path / "specs" / "proj" / "test-spec-001.md")
        assert expected in result1.files_written, "First write should write the file"
        assert expected in result2.files_skipped, "Second write should skip identical file"
        assert expected not in result2.files_written, "Second write should not re-write identical file"

    def test_changed_content_overwrites_file(self, tmp_path: Path) -> None:
        """Modifying the node causes the file to be overwritten."""
        node_v1 = _make_spec_node(title="Original Title")
        node_v2 = _make_spec_node(title="Updated Title")

        result1 = write_to_vault([node_v1], tmp_path, "proj")
        result2 = write_to_vault([node_v2], tmp_path, "proj")

        expected = str(tmp_path / "specs" / "proj" / "test-spec-001.md")
        assert expected in result1.files_written
        assert expected in result2.files_written, "Changed content should trigger overwrite"
        assert expected not in result2.files_skipped


class TestWarningReport:
    """Tests 11-12: warning reports are filed when parse_warnings exist."""

    def test_warning_report_filed_when_parse_warnings_exist(self, tmp_path: Path) -> None:
        """write_to_vault creates a warn-report-*.md when a node has parse_warnings."""
        node = _make_spec_node(
            parse_warnings=[
                {
                    "code": "test.warn",
                    "field": "goal",
                    "severity": "warn",
                    "message": "test warning message",
                }
            ]
        )
        result = write_to_vault([node], tmp_path, "proj")

        reports_dir = tmp_path / "specs" / "proj" / "reports"
        assert reports_dir.exists(), f"Reports directory not created: {reports_dir}"
        report_files = list(reports_dir.glob("warn-report-*.md"))
        assert len(report_files) == 1, f"Expected 1 report, found: {report_files}"
        assert str(report_files[0]) in result.files_written

    def test_no_warning_report_when_no_warnings(self, tmp_path: Path) -> None:
        """write_to_vault does not create a warning report when no warnings exist."""
        node = _make_spec_node()
        result = write_to_vault([node], tmp_path, "proj")

        reports_dir = tmp_path / "specs" / "proj" / "reports"
        if reports_dir.exists():
            report_files = list(reports_dir.glob("warn-report-*.md"))
            assert len(report_files) == 0, f"Unexpected reports created: {report_files}"

    def test_vault_write_result_has_correct_counts(self, tmp_path: Path) -> None:
        """VaultWriteResult accurately reports files_written, files_skipped, stubs_created."""
        node = _make_spec_node(depends_on=["missing-node-x"])
        result = write_to_vault([node], tmp_path, "proj")

        # 1 node written + 0 report (no parse_warnings)
        assert len(result.files_written) == 1, f"Expected 1 file_written, got: {result.files_written}"
        assert len(result.stubs_created) == 1, f"Expected 1 stub, got: {result.stubs_created}"
        assert result.files_skipped == []

    def test_warning_report_frontmatter_correct(self, tmp_path: Path) -> None:
        """Warning report has correct type and count fields in frontmatter."""
        node = _make_spec_node(
            parse_warnings=[
                {
                    "code": "test.err",
                    "field": "title",
                    "severity": "error",
                    "message": "something broken",
                },
                {
                    "code": "test.warn",
                    "field": "goal",
                    "severity": "warn",
                    "message": "minor issue",
                },
            ]
        )
        write_to_vault([node], tmp_path, "proj")

        reports_dir = tmp_path / "specs" / "proj" / "reports"
        report_files = list(reports_dir.glob("warn-report-*.md"))
        assert len(report_files) == 1

        fm, _ = read_frontmatter(report_files[0])
        assert fm.get("type") == "warning-report"
        assert fm.get("total_errors") == 1
        assert fm.get("total_warnings") == 1
        assert fm.get("total_info") == 0
