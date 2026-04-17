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

    def test_bare_angle_brackets_in_behavior(self):
        """extract_tasks() parses task block with bare > and < in behavior text."""
        from ironspec.parsers._plan import extract_tasks

        body = (
            '<task type="auto">\n'
            "  <name>Task with angles</name>\n"
            "  <behavior>\n"
            "    - Test: threshold 50% > 30% triggers promotion\n"
            "    - Test: frequency 25% < 30% does not trigger\n"
            "  </behavior>\n"
            "  <action>Implement threshold logic.</action>\n"
            "  <done>Done.</done>\n"
            "</task>\n"
        )
        tasks = extract_tasks(body)
        assert len(tasks) == 1
        assert tasks[0].get("parse_error") is not True
        assert tasks[0]["name"] == "Task with angles"
        # Content should preserve original angle bracket characters
        assert "50% > 30%" in tasks[0]["behavior"]
        assert "25% < 30%" in tasks[0]["behavior"]

    def test_angle_brackets_in_action(self):
        """extract_tasks() parses task block with list[str] in action text."""
        from ironspec.parsers._plan import extract_tasks

        body = (
            '<task type="auto">\n'
            "  <name>Task with generics</name>\n"
            "  <action>\n"
            "    Create a function that returns list[str] of names.\n"
            "  </action>\n"
            "  <done>Done.</done>\n"
            "</task>\n"
        )
        tasks = extract_tasks(body)
        assert len(tasks) == 1
        assert tasks[0].get("parse_error") is not True
        assert "list[str]" in tasks[0]["action"]

    def test_genuinely_malformed_still_detected(self):
        """extract_tasks() still detects genuinely malformed XML (missing closing tag)."""
        from ironspec.parsers._plan import extract_tasks

        body = (
            '<task type="auto">\n'
            "  <name>Bad task<name>\n"  # Missing / in closing tag
            "  <action>This will fail.</action>\n"
            "</task>\n"
        )
        tasks = extract_tasks(body)
        assert len(tasks) == 1
        assert tasks[0]["parse_error"] is True

    def test_real_plan_no_malformed_tasks(self):
        """extract_tasks() on real 01-02-PLAN.md returns tasks with parse_error=False."""
        from ironspec.parsers._plan import extract_tasks

        plan_path = Path(__file__).parent.parent / ".planning" / "phases" / "01-ir-schema-validation-script" / "01-02-PLAN.md"
        if not plan_path.exists():
            pytest.skip("Real PLAN.md not available")
        body = plan_path.read_text().split("---", 2)[2]
        tasks = extract_tasks(body)
        assert len(tasks) == 2
        for t in tasks:
            assert t.get("parse_error") is not True, f"Task should not have parse_error: {t.get('name', 'unknown')}"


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
# ---------------------------------------------------------------------------


class TestFullParserIntegration:
    """Tests for parse_gsd_project() with PLAN.md integration."""

    def test_parse_returns_plan_and_task_nodes(self, gsd_project_tree: Path):
        """parse_gsd_project() returns PlanNodes and TaskNodes in the flat node list."""
        from ironspec.parsers.gsd import parse_gsd_project

        nodes = parse_gsd_project(gsd_project_tree)
        types = [n.type for n in nodes]
        assert "plan" in types, "Should have PlanNodes"
        assert "task" in types, "Should have TaskNodes"

    def test_phase_node_children_include_plan_ids(self, gsd_project_tree: Path):
        """PhaseNode.children includes PlanNode IDs after full parse."""
        from ironspec.parsers.gsd import parse_gsd_project

        nodes = parse_gsd_project(gsd_project_tree)
        phase_nodes = [n for n in nodes if n.type == "phase"]
        plan_nodes = [n for n in nodes if n.type == "plan"]

        # Phase 1 should have PlanNode IDs in children
        phase1 = next(p for p in phase_nodes if "01" in p.id)
        plan_ids = [p.id for p in plan_nodes]

        # At least one PlanNode ID should be in phase1.children
        plan_in_children = [c for c in phase1.children if c in plan_ids]
        assert len(plan_in_children) > 0, "PhaseNode.children should contain PlanNode IDs"

    def test_total_node_count(self, gsd_project_tree: Path):
        """parse_gsd_project returns expected node count."""
        from ironspec.parsers.gsd import parse_gsd_project

        nodes = parse_gsd_project(gsd_project_tree)
        # At minimum: 1 SpecNode + 2 PhaseNodes + 1 PlanNode + 2 TaskNodes
        # + raw imports + ContextNode + ResearchNode
        assert len(nodes) >= 10

    def test_task_nodes_have_correct_derived_from(self, gsd_project_tree: Path):
        """TaskNodes should have derived_from pointing to raw import ID."""
        from ironspec.parsers.gsd import parse_gsd_project

        nodes = parse_gsd_project(gsd_project_tree)
        task_nodes = [n for n in nodes if n.type == "task"]
        raw_import_ids = [
            n.id for n in nodes
            if n.type == "context"
            and isinstance(n.extensions, dict)
            and n.extensions.get("data", {}).get("raw_import")
        ]
        for tn in task_nodes:
            assert tn.derived_from in raw_import_ids, (
                f"TaskNode {tn.id} derived_from should be a raw import ID"
            )


class TestSupersedes:
    """Tests for the supersedes chain in parse_gsd_project."""

    def test_idempotent_reparse_unchanged(self, gsd_project_tree: Path):
        """Second parse of unchanged project does not create new nodes when registry exists."""
        from ironspec.parsers.gsd import parse_gsd_project

        registry_path = gsd_project_tree / ".planning" / ".ironspec-registry.json"

        # First parse - creates registry
        nodes1 = parse_gsd_project(gsd_project_tree, registry_path=registry_path)
        assert registry_path.exists()

        # Second parse - should skip unchanged files
        nodes2 = parse_gsd_project(gsd_project_tree, registry_path=registry_path)

        # Node counts should be the same or fewer (no duplicate nodes)
        # The key invariant: no new raw imports created for unchanged files
        raw1 = [n for n in nodes1 if n.type == "context" and isinstance(n.extensions, dict) and n.extensions.get("data", {}).get("raw_import")]
        raw2 = [n for n in nodes2 if n.type == "context" and isinstance(n.extensions, dict) and n.extensions.get("data", {}).get("raw_import")]
        assert len(raw2) == 0, "No new raw imports should be created for unchanged files"

    def test_modified_file_creates_supersedes(self, gsd_project_tree: Path):
        """Modified PLAN.md creates new nodes with supersedes pointing to prior node IDs."""
        from ironspec.parsers.gsd import parse_gsd_project

        registry_path = gsd_project_tree / ".planning" / ".ironspec-registry.json"

        # First parse
        nodes1 = parse_gsd_project(gsd_project_tree, registry_path=registry_path)
        plan_nodes1 = [n for n in nodes1 if n.type == "plan"]

        # Modify a PLAN.md file
        plan_file = gsd_project_tree / ".planning" / "phases" / "01-foundation" / "01-01-PLAN.md"
        content = plan_file.read_text()
        plan_file.write_text(content + "\n<!-- modified -->\n")

        # Second parse
        nodes2 = parse_gsd_project(gsd_project_tree, registry_path=registry_path)
        plan_nodes2 = [n for n in nodes2 if n.type == "plan"]

        # New plan node should have supersedes pointing to prior plan node
        modified_plans = [n for n in plan_nodes2 if n.supersedes is not None]
        assert len(modified_plans) > 0, "Modified file should create node with supersedes"

        # The supersedes target should be the old node ID
        old_plan_ids = [n.id for n in plan_nodes1]
        for mp in modified_plans:
            assert mp.supersedes in old_plan_ids, (
                f"Supersedes {mp.supersedes} should point to a prior node ID"
            )

    def test_supersedes_on_new_node_not_old(self, gsd_project_tree: Path):
        """Supersedes link is set on the NEW node, not the old one."""
        from ironspec.parsers.gsd import parse_gsd_project

        registry_path = gsd_project_tree / ".planning" / ".ironspec-registry.json"

        # First parse
        nodes1 = parse_gsd_project(gsd_project_tree, registry_path=registry_path)

        # Modify a file
        ctx_file = gsd_project_tree / ".planning" / "phases" / "01-foundation" / "01-CONTEXT.md"
        content = ctx_file.read_text()
        ctx_file.write_text(content + "\n<!-- updated -->\n")

        # Second parse
        nodes2 = parse_gsd_project(gsd_project_tree, registry_path=registry_path)

        # Old nodes from first parse should NOT have supersedes set
        for n in nodes1:
            if n.type != "context" or (isinstance(n.extensions, dict) and n.extensions.get("data", {}).get("raw_import")):
                continue
            assert n.supersedes is None, f"Old node {n.id} should not have supersedes"

    def test_registry_updated_after_parse(self, gsd_project_tree: Path):
        """Registry file updated after parse with node IDs and checksums."""
        import json

        from ironspec.parsers.gsd import parse_gsd_project

        registry_path = gsd_project_tree / ".planning" / ".ironspec-registry.json"

        parse_gsd_project(gsd_project_tree, registry_path=registry_path)
        assert registry_path.exists()

        data = json.loads(registry_path.read_text())
        assert len(data) > 0, "Registry should have entries"

        # Each entry should have node_id and checksum
        for path, entry in data.items():
            assert "node_id" in entry, f"Entry for {path} missing node_id"
            assert "checksum" in entry, f"Entry for {path} missing checksum"


class TestSmokeIntegration:
    """Smoke test: parse this project's actual .planning/ directory."""

    def test_parse_actual_planning_directory(self, tmp_path: Path):
        """parse_gsd_project() on this project's actual .planning/ directory returns nodes without errors."""
        from ironspec.parsers.gsd import parse_gsd_project

        project_root = Path(__file__).parent.parent
        planning = project_root / ".planning"
        if not planning.exists():
            pytest.skip("No .planning/ directory in project root")

        # Use a temp registry to avoid polluting project with stale registry
        temp_registry = tmp_path / "test-registry.json"
        nodes = parse_gsd_project(project_root, registry_path=temp_registry)
        assert len(nodes) > 0

        # Should have at least a SpecNode
        types = [n.type for n in nodes]
        assert "spec" in types
        assert "phase" in types

        # Should now have PlanNodes and TaskNodes
        assert "plan" in types, "Live parse should produce PlanNodes"
        assert "task" in types, "Live parse should produce TaskNodes"

    def test_no_malformed_tasks_in_project(self, tmp_path: Path):
        """parse_gsd_project on this project's .planning/ produces zero malformed tasks."""
        from ironspec.parsers.gsd import parse_gsd_project

        project_root = Path(__file__).parent.parent
        planning = project_root / ".planning"
        if not planning.exists():
            pytest.skip("No .planning/ directory in project root")

        temp_registry = tmp_path / "test-registry.json"
        nodes = parse_gsd_project(project_root, registry_path=temp_registry)
        task_nodes = [n for n in nodes if n.type == "task"]
        malformed = [n for n in task_nodes if "Malformed" in n.title]
        assert len(malformed) == 0, (
            f"Found {len(malformed)} malformed tasks: {[n.title for n in malformed]}"
        )
