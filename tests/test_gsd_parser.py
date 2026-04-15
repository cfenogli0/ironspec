"""Tests for the GSD parser: PLAN.md parsing, XML task extraction, supersedes chain."""

from __future__ import annotations

from pathlib import Path

import pytest


# ---------------------------------------------------------------------------
# Task 1: extract_tasks and parse_plan_file tests
# ---------------------------------------------------------------------------

class TestExtractTasks:
    """Tests for extract_tasks() function."""

    def test_extracts_two_tasks_from_plan_body(self, gsd_plan_content: str):
        """extract_tasks() with 2 task blocks returns 2 task dicts."""
        from ironspec.parsers._plan import extract_tasks

        # Strip frontmatter to get body only
        body = gsd_plan_content.split("---", 2)[2]
        tasks = extract_tasks(body)
        assert len(tasks) == 2
        assert tasks[0]["name"] == "Task 1: User CRUD endpoints"
        assert tasks[1]["name"] == "Task 2: Authentication middleware"
        assert tasks[0]["type"] == "auto"
        assert tasks[0]["tdd"] is True
        assert tasks[1]["tdd"] is False

    def test_strips_code_blocks_before_extraction(self, gsd_plan_with_code_blocks: str):
        """extract_tasks() strips fenced code blocks to avoid false positives."""
        from ironspec.parsers._plan import extract_tasks

        body = gsd_plan_with_code_blocks.split("---", 2)[2]
        tasks = extract_tasks(body)
        assert len(tasks) == 1
        assert tasks[0]["name"] == "Real task outside code block"

    def test_handles_nested_verify_automated(self, gsd_plan_content: str):
        """extract_tasks() extracts nested verify/automated element."""
        from ironspec.parsers._plan import extract_tasks

        body = gsd_plan_content.split("---", 2)[2]
        tasks = extract_tasks(body)
        verify = tasks[0]["verify"]
        assert verify is not None
        assert "automated" in verify
        assert "pytest tests/test_api.py -x" in verify["automated"]

    def test_malformed_task_returns_parse_error(self, gsd_plan_malformed_content: str):
        """extract_tasks() with malformed task block returns partial dict with parse_error=True."""
        from ironspec.parsers._plan import extract_tasks

        body = gsd_plan_malformed_content.split("---", 2)[2]
        tasks = extract_tasks(body)
        assert len(tasks) == 2
        # First task should parse fine
        assert tasks[0].get("parse_error") is not True
        assert tasks[0]["name"] == "Good task"
        # Second task is malformed
        assert tasks[1]["parse_error"] is True
        assert "raw" in tasks[1]

    def test_extracts_files_and_read_first(self, gsd_plan_content: str):
        """extract_tasks() extracts files and read_first fields."""
        from ironspec.parsers._plan import extract_tasks

        body = gsd_plan_content.split("---", 2)[2]
        tasks = extract_tasks(body)
        assert tasks[0]["files"] is not None
        assert "src/api.py" in tasks[0]["files"]
        assert tasks[0]["read_first"] is not None
        assert "docs/api-spec.md" in tasks[0]["read_first"]


class TestParsePlanFile:
    """Tests for parse_plan_file() function."""

    def test_returns_plan_node_and_task_nodes(self, gsd_plan_file: Path):
        """parse_plan_file() returns (PlanNode, list[TaskNode], list[ParseWarning])."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, task_nodes, warnings = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        assert plan_node is not None
        assert len(task_nodes) == 2
        assert plan_node.type == "plan"
        for tn in task_nodes:
            assert tn.type == "task"

    def test_plan_node_goal_from_objective(self, gsd_plan_file: Path):
        """PlanNode.goal populated from <objective> section."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, _, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        assert "REST API endpoints" in plan_node.goal

    def test_plan_node_context_from_context_section(self, gsd_plan_file: Path):
        """PlanNode.context populated from <context> section."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, _, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        assert "@docs/api-spec.md" in plan_node.context

    def test_plan_node_extensions_gsd(self, gsd_plan_file: Path):
        """PlanNode.extensions contains wave, depends_on, autonomous from frontmatter."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, _, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        ext = plan_node.extensions
        assert ext is not None
        gsd_data = ext.get("data", ext) if isinstance(ext, dict) else ext
        # Check GSD-specific data is present
        if isinstance(ext, dict) and "data" in ext:
            gsd_data = ext["data"]
        else:
            gsd_data = ext
        assert "wave" in gsd_data or (isinstance(ext, dict) and "data" in ext and "wave" in ext["data"])

    def test_plan_node_children_are_task_ids(self, gsd_plan_file: Path):
        """PlanNode.children contains IDs of all TaskNodes."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, task_nodes, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        assert len(plan_node.children) == 2
        for tn in task_nodes:
            assert tn.id in plan_node.children

    def test_task_node_title_from_name(self, gsd_plan_file: Path):
        """TaskNode.title from <name> element text."""
        from ironspec.parsers._plan import parse_plan_file

        _, task_nodes, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        assert task_nodes[0].title == "Task 1: User CRUD endpoints"
        assert task_nodes[1].title == "Task 2: Authentication middleware"

    def test_task_node_description_from_action(self, gsd_plan_file: Path):
        """TaskNode.description from <action> element text."""
        from ironspec.parsers._plan import parse_plan_file

        _, task_nodes, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        assert "CRUD endpoints" in task_nodes[0].description

    def test_task_node_acceptance_criteria(self, gsd_plan_file: Path):
        """TaskNode.acceptance_criteria from acceptance_criteria or behavior element."""
        from ironspec.parsers._plan import parse_plan_file

        _, task_nodes, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        # First task has both behavior and acceptance_criteria
        criteria = task_nodes[0].acceptance_criteria
        assert len(criteria) > 0

    def test_task_node_extensions_gsd(self, gsd_plan_file: Path):
        """TaskNode.extensions.gsd contains task_type, tdd, files, verify."""
        from ironspec.parsers._plan import parse_plan_file

        _, task_nodes, _ = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        ext = task_nodes[0].extensions
        assert ext is not None
        gsd_data = ext["data"] if isinstance(ext, dict) and "data" in ext else ext
        assert gsd_data.get("task_type") == "auto"
        assert gsd_data.get("tdd") is True

    def test_frontmatter_plan_number_normalized(self, gsd_plan_malformed_file: Path):
        """PLAN.md frontmatter plan field (YAML integer) normalized to string '01'."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, _, _ = parse_plan_file(
            gsd_plan_malformed_file, "test-project", "01", "raw-import-id"
        )
        # The plan ID should contain "01" not "1"
        assert "-01" in plan_node.id

    def test_frontmatter_depends_on_null_normalized(self, gsd_plan_malformed_file: Path):
        """PLAN.md frontmatter depends_on null normalized to empty list."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, _, _ = parse_plan_file(
            gsd_plan_malformed_file, "test-project", "01", "raw-import-id"
        )
        ext = plan_node.extensions
        gsd_data = ext["data"] if isinstance(ext, dict) and "data" in ext else ext
        assert gsd_data.get("depends_on") == []

    def test_parse_warnings_for_unmapped_sections(self, gsd_plan_file: Path):
        """ParseWarning attached for unmapped PLAN.md sections."""
        from ironspec.parsers._plan import parse_plan_file

        _, _, warnings = parse_plan_file(
            gsd_plan_file, "test-project", "02", "raw-import-id"
        )
        # Should have warnings for execution_context, output, verification, success_criteria
        warning_fields = [w.field for w in warnings]
        assert any("execution_context" in f or "unmapped" in f for f in warning_fields)

    def test_malformed_task_creates_partial_node(self, gsd_plan_malformed_file: Path):
        """Malformed task block creates TaskNode with parse_error in extensions."""
        from ironspec.parsers._plan import parse_plan_file

        plan_node, task_nodes, warnings = parse_plan_file(
            gsd_plan_malformed_file, "test-project", "01", "raw-import-id"
        )
        # Should have 2 task nodes (one good, one partial)
        assert len(task_nodes) == 2
        # Good task
        assert task_nodes[0].title == "Good task"
        # Malformed task should have parse_error in extensions
        ext = task_nodes[1].extensions
        gsd_data = ext["data"] if isinstance(ext, dict) and "data" in ext else ext
        assert gsd_data.get("parse_error") is True


# ---------------------------------------------------------------------------
# Task 2: Full parser integration and supersedes chain tests
# (These will be added in Task 2)
# ---------------------------------------------------------------------------
