"""Shared test fixtures for ironspec tests."""

from __future__ import annotations

from pathlib import Path

import pytest


@pytest.fixture
def gsd_project_tree(tmp_path: Path) -> Path:
    """Create a realistic GSD project directory tree."""
    planning = tmp_path / ".planning"
    planning.mkdir()

    # ROADMAP.md
    (planning / "ROADMAP.md").write_text(
        "# Test Project\n\n"
        "## Overview\n\nA test project for parser validation.\n\n"
        "## Phases\n\n"
        "- [x] **Phase 1: Foundation** - Build the base\n"
        "- [ ] **Phase 2: Features** - Add features\n\n"
        "## Phase Details\n\n"
        "### Phase 1: Foundation\n\n"
        "**Goal** Build the foundation layer\n"
        "**Success Criteria**\n"
        "  1. All models defined\n"
        "  2. Tests passing\n\n"
        "### Phase 2: Features\n\n"
        "**Goal** Add user-facing features\n",
        encoding="utf-8",
    )

    # Phase directories
    phase1 = planning / "phases" / "01-foundation"
    phase1.mkdir(parents=True)
    phase2 = planning / "phases" / "02-features"
    phase2.mkdir(parents=True)

    # Phase 1 files
    (phase1 / "01-CONTEXT.md").write_text(
        "---\ntitle: Foundation Context\n---\n\nContext for phase 1.\n",
        encoding="utf-8",
    )
    (phase1 / "01-RESEARCH.md").write_text(
        "---\ntitle: Foundation Research\ndomain: testing\n---\n\nResearch content.\n",
        encoding="utf-8",
    )
    (phase1 / "01-01-PLAN.md").write_text(
        '---\nphase: 01-foundation\nplan: 01\ntype: execute\nwave: 1\n'
        'depends_on: []\nfiles_modified:\n  - src/models.py\nautonomous: true\n'
        'requirements: [REQ-01]\nmust_haves:\n  truths:\n    - "models work"\n---\n\n'
        "<objective>\nBuild the foundation models.\n</objective>\n\n"
        "<context>\n@docs/schema.md\n</context>\n\n"
        "<tasks>\n\n"
        '<task type="auto" tdd="true">\n'
        "  <name>Task 1: Create models</name>\n"
        "  <files>src/models.py, tests/test_models.py</files>\n"
        "  <read_first>docs/schema.md</read_first>\n"
        "  <behavior>\n"
        "    - Test: Model creates successfully with valid data\n"
        "    - Test: Model rejects invalid data\n"
        "  </behavior>\n"
        "  <action>\n"
        "    Create the Pydantic models for the IR schema.\n"
        "  </action>\n"
        "  <verify>\n"
        "    <automated>pytest tests/test_models.py -x</automated>\n"
        "  </verify>\n"
        "  <acceptance_criteria>\n"
        "    - Models instantiate with valid data\n"
        "    - Invalid data raises ValidationError\n"
        "  </acceptance_criteria>\n"
        "  <done>\n"
        "    Models created and tested.\n"
        "  </done>\n"
        "</task>\n\n"
        '<task type="auto">\n'
        "  <name>Task 2: Add validators</name>\n"
        "  <files>src/models.py</files>\n"
        "  <action>\n"
        "    Add cross-field validators.\n"
        "  </action>\n"
        "  <verify>\n"
        "    <automated>pytest tests/ -x</automated>\n"
        "  </verify>\n"
        "  <acceptance_criteria>\n"
        "    - Validators catch invalid cross-field combinations\n"
        "  </acceptance_criteria>\n"
        "  <done>\n"
        "    Validators working.\n"
        "  </done>\n"
        "</task>\n\n"
        "</tasks>\n\n"
        "<verification>\npytest tests/ -x -v\n</verification>\n\n"
        "<success_criteria>\n- Models complete\n- Tests pass\n</success_criteria>\n\n"
        "<output>\nCreate summary.\n</output>\n",
        encoding="utf-8",
    )

    return tmp_path


@pytest.fixture
def gsd_minimal_tree(tmp_path: Path) -> Path:
    """Create a minimal GSD project tree (ROADMAP + one empty phase)."""
    planning = tmp_path / ".planning"
    planning.mkdir()
    (planning / "ROADMAP.md").write_text(
        "# Minimal Project\n\n## Phases\n\n"
        "- [ ] **Phase 1: Setup** - Initial setup\n",
        encoding="utf-8",
    )
    phase1 = planning / "phases" / "01-setup"
    phase1.mkdir(parents=True)
    (phase1 / "01-01-PLAN.md").write_text(
        "---\nphase: 01-setup\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n---\n\n"
        "<objective>\nSet up the project.\n</objective>\n\n"
        "<tasks>\n"
        '<task type="auto">\n'
        "  <name>Task 1: Init</name>\n"
        "  <action>Initialize project.</action>\n"
        "  <done>Done.</done>\n"
        "</task>\n"
        "</tasks>\n",
        encoding="utf-8",
    )
    return tmp_path


@pytest.fixture
def gsd_plan_content() -> str:
    """Realistic PLAN.md content string with 2 task blocks."""
    return (
        '---\nphase: 02-features\nplan: 02\ntype: execute\nwave: 2\n'
        'depends_on: ["02-01"]\nfiles_modified:\n  - src/api.py\n  - src/models.py\n'
        'autonomous: true\nrequirements: [FEAT-01, FEAT-02]\n'
        'must_haves:\n  truths:\n    - "API endpoint works"\n'
        '  artifacts:\n    - path: "src/api.py"\n      provides: "REST API"\n---\n\n'
        "<objective>\nBuild the REST API endpoints for user management.\n</objective>\n\n"
        "<context>\n@docs/api-spec.md\n@src/models.py\n</context>\n\n"
        "<execution_context>\n@workflows/execute-plan.md\n</execution_context>\n\n"
        "<tasks>\n\n"
        '<task type="auto" tdd="true">\n'
        "  <name>Task 1: User CRUD endpoints</name>\n"
        "  <files>src/api.py, tests/test_api.py</files>\n"
        "  <read_first>docs/api-spec.md, src/models.py</read_first>\n"
        "  <behavior>\n"
        "    - Test: GET /users returns 200 with user list\n"
        "    - Test: POST /users creates a new user\n"
        "  </behavior>\n"
        "  <action>\n"
        "    Implement CRUD endpoints for the User resource.\n"
        "  </action>\n"
        "  <verify>\n"
        "    <automated>pytest tests/test_api.py -x</automated>\n"
        "  </verify>\n"
        "  <acceptance_criteria>\n"
        "    - GET /users returns user list\n"
        "    - POST /users creates user\n"
        "  </acceptance_criteria>\n"
        "  <done>\n"
        "    CRUD endpoints implemented and tested.\n"
        "  </done>\n"
        "</task>\n\n"
        '<task type="auto">\n'
        "  <name>Task 2: Authentication middleware</name>\n"
        "  <files>src/auth.py</files>\n"
        "  <action>\n"
        "    Add JWT authentication middleware.\n"
        "  </action>\n"
        "  <verify>\n"
        "    <automated>pytest tests/ -x</automated>\n"
        "  </verify>\n"
        "  <acceptance_criteria>\n"
        "    - Protected routes require valid JWT\n"
        "  </acceptance_criteria>\n"
        "  <done>\n"
        "    Auth middleware complete.\n"
        "  </done>\n"
        "</task>\n\n"
        "</tasks>\n\n"
        "<verification>\npytest tests/ -x -v\n</verification>\n\n"
        "<success_criteria>\n- API endpoints work\n- Auth middleware works\n</success_criteria>\n\n"
        "<output>\nCreate summary.\n</output>\n"
    )


@pytest.fixture
def gsd_plan_file(tmp_path: Path, gsd_plan_content: str) -> Path:
    """Write gsd_plan_content to a temp PLAN.md file."""
    plan_path = tmp_path / "02-02-PLAN.md"
    plan_path.write_text(gsd_plan_content, encoding="utf-8")
    return plan_path


@pytest.fixture
def gsd_plan_malformed_content() -> str:
    """PLAN.md content with a malformed task block."""
    return (
        "---\nphase: 01-test\nplan: 1\ntype: execute\nwave: 1\n"
        "depends_on:\nautonomous: true\n---\n\n"
        "<objective>\nTest objective.\n</objective>\n\n"
        "<tasks>\n\n"
        '<task type="auto">\n'
        "  <name>Good task</name>\n"
        "  <action>Do something.</action>\n"
        "  <done>Done.</done>\n"
        "</task>\n\n"
        '<task type="auto">\n'
        "  <name>Bad task<name>\n"  # Malformed: missing / in closing tag
        "  <action>This will fail XML parsing.</action>\n"
        "</task>\n\n"
        "</tasks>\n"
    )


@pytest.fixture
def gsd_plan_malformed_file(tmp_path: Path, gsd_plan_malformed_content: str) -> Path:
    """Write malformed plan content to a temp file."""
    plan_path = tmp_path / "01-01-PLAN.md"
    plan_path.write_text(gsd_plan_malformed_content, encoding="utf-8")
    return plan_path


@pytest.fixture
def gsd_plan_with_code_blocks() -> str:
    """PLAN.md content with code blocks containing XML task-like tags."""
    return (
        "---\nphase: 01-test\nplan: 01\ntype: execute\nwave: 1\n"
        "depends_on: []\nautonomous: true\n---\n\n"
        "<objective>\nTest code block stripping.\n</objective>\n\n"
        "Here is an example of a task block in a code block:\n\n"
        "```xml\n"
        '<task type="auto">\n'
        "  <name>Fake task in code block</name>\n"
        "  <action>This should be ignored.</action>\n"
        "</task>\n"
        "```\n\n"
        "<tasks>\n\n"
        '<task type="auto">\n'
        "  <name>Real task outside code block</name>\n"
        "  <action>This is the real task.</action>\n"
        "  <done>Real done.</done>\n"
        "</task>\n\n"
        "</tasks>\n"
    )
