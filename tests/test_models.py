"""Tests for IronSpec Pydantic IR node models, validators, enums, and discriminated union."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    AnyIRNodeAdapter,
    AcceptanceCriterion,
    ConstitutionNode,
    ContextNode,
    EmitTarget,
    EmitWarning,
    Extensions,
    NodeType,
    ParseWarning,
    PhaseNode,
    PlanNode,
    ResearchNode,
    SourceToolEnum,
    SpecNode,
    StatusEnum,
    TaskNode,
    WarningSeverity,
)


# ---------------------------------------------------------------------------
# Fixtures (minimal valid data for each node type)
# ---------------------------------------------------------------------------


@pytest.fixture
def valid_spec_data():
    return {
        "id": "test-spec-001",
        "title": "Test Spec",
        "type": "spec",
        "acceptance_criteria": [{"description": "Works", "verifiable": True}],
    }


@pytest.fixture
def valid_constitution_data():
    return {
        "id": "test-const-001",
        "title": "Test Constitution",
        "type": "constitution",
        "principles": ["Be consistent", "Be clear"],
    }


@pytest.fixture
def valid_phase_data():
    return {
        "id": "test-phase-001",
        "title": "Test Phase",
        "type": "phase",
        "acceptance_criteria": [{"description": "Phase passes"}],
    }


@pytest.fixture
def valid_plan_data():
    return {
        "id": "test-plan-001",
        "title": "Test Plan",
        "type": "plan",
    }


@pytest.fixture
def valid_task_data():
    return {
        "id": "test-task-001",
        "title": "Test Task",
        "type": "task",
        "description": "Do something important",
        "acceptance_criteria": [{"description": "Task works"}],
    }


@pytest.fixture
def valid_context_data():
    return {
        "id": "test-ctx-001",
        "title": "Test Context",
        "type": "context",
        "content": "Some context information",
    }


@pytest.fixture
def valid_research_data():
    return {
        "id": "test-res-001",
        "title": "Test Research",
        "type": "research",
        "content": "Research findings here",
        "domain": "testing",
    }


# ---------------------------------------------------------------------------
# TestSpecNode
# ---------------------------------------------------------------------------


class TestSpecNode:
    def test_valid_creation(self, valid_spec_data):
        node = SpecNode(**valid_spec_data)
        assert node.id == "test-spec-001"
        assert node.title == "Test Spec"
        assert node.type == "spec"
        assert len(node.acceptance_criteria) == 1

    def test_rejects_empty_acceptance_criteria(self):
        with pytest.raises(ValidationError, match="acceptance_criteria"):
            SpecNode(
                id="test-spec-002",
                title="Empty Criteria",
                type="spec",
                acceptance_criteria=[],
            )

    def test_fields_populated(self, valid_spec_data):
        node = SpecNode(**valid_spec_data)
        assert node.acceptance_criteria[0].description == "Works"
        assert node.acceptance_criteria[0].verifiable is True


# ---------------------------------------------------------------------------
# TestConstitutionNode
# ---------------------------------------------------------------------------


class TestConstitutionNode:
    def test_valid_creation(self, valid_constitution_data):
        node = ConstitutionNode(**valid_constitution_data)
        assert node.id == "test-const-001"
        assert node.type == "constitution"

    def test_principles_field(self, valid_constitution_data):
        node = ConstitutionNode(**valid_constitution_data)
        assert node.principles == ["Be consistent", "Be clear"]
        assert len(node.principles) == 2


# ---------------------------------------------------------------------------
# TestPhaseNode
# ---------------------------------------------------------------------------


class TestPhaseNode:
    def test_valid_creation(self, valid_phase_data):
        node = PhaseNode(**valid_phase_data)
        assert node.id == "test-phase-001"
        assert node.type == "phase"

    def test_acceptance_criteria(self, valid_phase_data):
        node = PhaseNode(**valid_phase_data)
        assert len(node.acceptance_criteria) == 1
        assert node.acceptance_criteria[0].description == "Phase passes"


# ---------------------------------------------------------------------------
# TestPlanNode
# ---------------------------------------------------------------------------


class TestPlanNode:
    def test_valid_creation(self, valid_plan_data):
        node = PlanNode(**valid_plan_data)
        assert node.id == "test-plan-001"
        assert node.type == "plan"

    def test_children_list(self, valid_plan_data):
        valid_plan_data["children"] = ["task-001", "task-002"]
        node = PlanNode(**valid_plan_data)
        assert node.children == ["task-001", "task-002"]


# ---------------------------------------------------------------------------
# TestTaskNode
# ---------------------------------------------------------------------------


class TestTaskNode:
    def test_valid_creation(self, valid_task_data):
        node = TaskNode(**valid_task_data)
        assert node.id == "test-task-001"
        assert node.type == "task"

    def test_description_and_acceptance_criteria(self, valid_task_data):
        node = TaskNode(**valid_task_data)
        assert node.description == "Do something important"
        assert len(node.acceptance_criteria) == 1


# ---------------------------------------------------------------------------
# TestContextNode
# ---------------------------------------------------------------------------


class TestContextNode:
    def test_valid_creation(self, valid_context_data):
        node = ContextNode(**valid_context_data)
        assert node.id == "test-ctx-001"
        assert node.type == "context"

    def test_content_field(self, valid_context_data):
        node = ContextNode(**valid_context_data)
        assert node.content == "Some context information"


# ---------------------------------------------------------------------------
# TestResearchNode
# ---------------------------------------------------------------------------


class TestResearchNode:
    def test_valid_creation(self, valid_research_data):
        node = ResearchNode(**valid_research_data)
        assert node.id == "test-res-001"
        assert node.type == "research"

    def test_content_and_domain(self, valid_research_data):
        node = ResearchNode(**valid_research_data)
        assert node.content == "Research findings here"
        assert node.domain == "testing"


# ---------------------------------------------------------------------------
# TestCrossFieldValidators
# ---------------------------------------------------------------------------


class TestCrossFieldValidators:
    def test_rejects_blocked_without_blocked_by(self):
        with pytest.raises(ValidationError, match="blocked_by is required"):
            PlanNode(
                id="test-blocked-001",
                title="Blocked Plan",
                type="plan",
                status="blocked",
            )

    def test_accepts_blocked_with_blocked_by(self):
        node = PlanNode(
            id="test-blocked-002",
            title="Blocked Plan",
            type="plan",
            status="blocked",
            blocked_by="other-plan-001",
        )
        assert node.status == "blocked"
        assert node.blocked_by == "other-plan-001"

    def test_rejects_source_tool_gsd_without_derived_from(self):
        with pytest.raises(ValidationError, match="derived_from is required"):
            PlanNode(
                id="test-gsd-001",
                title="GSD Plan",
                type="plan",
                source_tool="gsd",
            )

    def test_accepts_source_tool_gsd_with_derived_from(self):
        node = PlanNode(
            id="test-gsd-002",
            title="GSD Plan",
            type="plan",
            source_tool="gsd",
            derived_from="raw-import-001",
        )
        assert node.source_tool == "gsd"
        assert node.derived_from == "raw-import-001"

    def test_accepts_source_tool_native_without_derived_from(self):
        node = PlanNode(
            id="test-native-001",
            title="Native Plan",
            type="plan",
            source_tool="native",
        )
        assert node.source_tool == "native"
        assert node.derived_from is None

    def test_rejects_schema_version_major_mismatch(self):
        with pytest.raises(ValidationError, match="major version mismatch"):
            PlanNode(
                id="test-ver-001",
                title="Wrong Version",
                type="plan",
                schema_version="1.0.0",
            )

    def test_accepts_schema_version_same_major_different_minor(self):
        node = PlanNode(
            id="test-ver-002",
            title="Compatible Version",
            type="plan",
            schema_version="0.9.0",
        )
        assert node.schema_version == "0.9.0"


# ---------------------------------------------------------------------------
# TestEnums
# ---------------------------------------------------------------------------


class TestEnums:
    def test_node_type_values(self):
        values = {e.value for e in NodeType}
        expected = {"spec", "constitution", "phase", "plan", "task", "context", "research"}
        assert values == expected
        assert len(NodeType) == 7

    def test_status_enum_values(self):
        values = {e.value for e in StatusEnum}
        expected = {"draft", "ready", "in_progress", "blocked", "done", "deprecated"}
        assert values == expected
        assert len(StatusEnum) == 6

    def test_source_tool_enum_values(self):
        values = {e.value for e in SourceToolEnum}
        expected = {"gsd", "speckit", "bmad", "openspec", "native", "unknown"}
        assert values == expected
        assert len(SourceToolEnum) == 6


# ---------------------------------------------------------------------------
# TestDiscriminatedUnion
# ---------------------------------------------------------------------------


class TestDiscriminatedUnion:
    def test_dispatches_spec_node(self, valid_spec_data):
        node = AnyIRNodeAdapter.validate_python(valid_spec_data)
        assert isinstance(node, SpecNode)
        assert node.type == "spec"

    def test_dispatches_task_node(self, valid_task_data):
        node = AnyIRNodeAdapter.validate_python(valid_task_data)
        assert isinstance(node, TaskNode)
        assert node.type == "task"

    def test_rejects_invalid_type(self):
        with pytest.raises(ValidationError):
            AnyIRNodeAdapter.validate_python(
                {
                    "id": "test-invalid-001",
                    "title": "Invalid",
                    "type": "nonexistent_type",
                }
            )


# ---------------------------------------------------------------------------
# TestSubModels
# ---------------------------------------------------------------------------


class TestSubModels:
    def test_parse_warning(self):
        pw = ParseWarning(
            code="PARS-01",
            field="title",
            severity="warn",
            message="Title truncated",
        )
        assert pw.code == "PARS-01"
        assert pw.field == "title"
        assert pw.severity == "warn"
        assert pw.message == "Title truncated"

    def test_emit_warning(self):
        ew = EmitWarning(
            code="EMIT-01",
            field="goal",
            severity="error",
            message="Goal field empty",
        )
        assert ew.code == "EMIT-01"
        assert ew.field == "goal"
        assert ew.severity == "error"
        assert ew.message == "Goal field empty"

    def test_acceptance_criterion(self):
        ac = AcceptanceCriterion(description="Passes all tests")
        assert ac.description == "Passes all tests"
        assert ac.verifiable is True  # default

    def test_extensions(self):
        ext = Extensions(tool="gsd", data={"wave": 2, "autonomous": True})
        assert ext.tool == "gsd"
        assert ext.data == {"wave": 2, "autonomous": True}

    def test_emit_target(self):
        et = EmitTarget(tool="gsd")
        assert et.tool == "gsd"
        assert et.emitted_at is None

    def test_warning_severity_enum(self):
        values = {e.value for e in WarningSeverity}
        assert values == {"info", "warn", "error"}


# ---------------------------------------------------------------------------
# TestSerialization
# ---------------------------------------------------------------------------


class TestSerialization:
    def test_use_enum_values_serializes_as_string(self):
        node = PlanNode(
            id="test-ser-001",
            title="Serialization Test",
            type="plan",
            status="ready",
        )
        # With use_enum_values=True, status should be a string, not an enum
        assert isinstance(node.status, str)
        assert node.status == "ready"

    def test_model_json_schema_returns_valid_schema(self):
        node_classes = [
            SpecNode,
            ConstitutionNode,
            PhaseNode,
            PlanNode,
            TaskNode,
            ContextNode,
            ResearchNode,
        ]
        for cls in node_classes:
            schema = cls.model_json_schema()
            assert isinstance(schema, dict)
            assert "properties" in schema
            assert "type" in schema["properties"]

    def test_all_node_types_have_literal_type_discriminator(self):
        """Each node type's type field should be a Literal for discrimination."""
        node_classes = {
            SpecNode: "spec",
            ConstitutionNode: "constitution",
            PhaseNode: "phase",
            PlanNode: "plan",
            TaskNode: "task",
            ContextNode: "context",
            ResearchNode: "research",
        }
        for cls, expected_type in node_classes.items():
            node = cls(
                id=f"test-{expected_type}-001",
                title=f"Test {expected_type}",
                **(
                    {"acceptance_criteria": [{"description": "x"}]}
                    if cls is SpecNode
                    else {}
                ),
            )
            assert node.type == expected_type
