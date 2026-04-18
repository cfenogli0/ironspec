"""PLAN.md parsing with XML task block extraction.

Extracts PlanNode and TaskNode instances from GSD PLAN.md files.
XML task blocks are parsed with xml.etree.ElementTree after code-block stripping.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models.base import CURRENT_SCHEMA_VERSION
from ironspec.models.plan import PlanNode
from ironspec.models.task import TaskNode
from ironspec.models.warnings import AcceptanceCriterion, ParseWarning


# Regex to strip fenced code blocks (avoid false positives from code examples)
_CODE_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)

# Regex to extract <task>...</task> blocks.
# The closing </task> must be at the start of a line (with optional whitespace)
# to avoid matching </task> that appears in content text (e.g., regex patterns
# or documentation referencing task blocks).
_TASK_RE = re.compile(r"<task\b[^>]*>.*?^[ \t]*</task>", re.DOTALL | re.MULTILINE)

# Known GSD XML tag names that are direct children of <task> blocks
_KNOWN_TAGS = frozenset({
    "task", "name", "files", "read_first", "behavior", "action",
    "verify", "automated", "acceptance_criteria", "done",
})

# Build alternation pattern for tag names
_KNOWN_TAG_PATTERN = "|".join(re.escape(t) for t in sorted(_KNOWN_TAGS))


def _escape_bare_angles(block: str) -> str:
    """Escape bare < and > in text content, preserving known XML tags.

    Processes line-by-line. A line is treated as containing real XML tags if
    it starts with optional whitespace followed by an opening or closing known
    tag. On such lines, known tags are preserved and other content is escaped.
    On non-tag lines, ALL < > & are escaped.

    This handles content like '50% > 30%', 'list[str]', 'Literal["<value>"]',
    and documentation referencing '</task>' mid-line in action text.
    """
    # Pattern for a line that starts with a known tag (opening or closing)
    tag_line_re = re.compile(
        rf"^([ \t]*)(</?)({_KNOWN_TAG_PATTERN})([^>]*>)(.*?)$"
    )
    # Pattern to find closing tags on the same line after content
    closing_tag_re = re.compile(
        rf"(</(?:{_KNOWN_TAG_PATTERN})>)"
    )

    result_lines = []
    for line in block.split("\n"):
        m = tag_line_re.match(line)
        if m:
            indent, bracket, tag_name, tag_rest, remainder = m.groups()
            # Preserve the opening/closing tag
            escaped_line = indent + bracket + tag_name + tag_rest
            # Process remainder: may contain a closing tag (e.g., <name>text</name>)
            if remainder:
                # Check if remainder ends with a closing tag for the same element
                cm = closing_tag_re.search(remainder)
                if cm:
                    # Split into content before closing tag and the closing tag
                    before = remainder[:cm.start()]
                    closing = cm.group(1)
                    after = remainder[cm.end():]
                    before = before.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    after = after.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    escaped_line += before + closing + after
                else:
                    # No closing tag, escape the remainder
                    remainder = remainder.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    escaped_line += remainder
            result_lines.append(escaped_line)
        else:
            # Non-tag line: escape everything
            escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            result_lines.append(escaped)
    return "\n".join(result_lines)


def _unescape_xml(text: str | None) -> str | None:
    """Unescape XML entities back to original characters.

    ET.fromstring handles &lt; &gt; &amp; natively in .text properties,
    so this is only needed if we manually process raw text. In practice,
    ET already returns unescaped text from .text attributes, but we call
    this as a safety net.
    """
    if text is None:
        return None
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")

# Regex to extract XML sections from PLAN.md body
_OBJECTIVE_RE = re.compile(r"<objective>\s*(.*?)\s*</objective>", re.DOTALL)
_CONTEXT_RE = re.compile(r"<context>\s*(.*?)\s*</context>", re.DOTALL)

# Unmapped sections that produce ParseWarnings
_UNMAPPED_SECTIONS = [
    "execution_context",
    "output",
    "verification",
    "success_criteria",
    "interfaces",
]


def _get_text(root: ET.Element, tag: str) -> str | None:
    """Get text content of a child element, or None if missing."""
    elem = root.find(tag)
    if elem is None:
        return None
    # For elements with mixed content (text + sub-elements), get all text
    text = elem.text or ""
    # Also gather tail text from sub-elements
    for child in elem:
        if child.text:
            text += child.text
        if child.tail:
            text += child.tail
    text = text.strip()
    return text if text else None


def _extract_verify(root: ET.Element) -> dict | None:
    """Extract verify element with automated sub-element."""
    verify_elem = root.find("verify")
    if verify_elem is None:
        return None

    result = {}
    automated = verify_elem.find("automated")
    if automated is not None and automated.text:
        result["automated"] = automated.text.strip()

    # Include any direct text from verify element
    if verify_elem.text and verify_elem.text.strip():
        result["text"] = verify_elem.text.strip()

    return result if result else None


def extract_tasks(plan_body: str) -> list[dict]:
    """Extract <task> blocks from PLAN.md body, ignoring code blocks.

    Strategy:
    1. Strip fenced code blocks to avoid false positives
    2. Regex-extract <task>...</task> blocks
    3. Parse each block with xml.etree.ElementTree
    4. Return list of dicts with task attributes and child elements

    On ET.ParseError, creates partial dict with raw content and parse_error=True (D-20).
    """
    # Step 1: Remove code blocks
    stripped = _CODE_BLOCK_RE.sub("", plan_body)

    # Step 2: Extract task blocks
    blocks = _TASK_RE.findall(stripped)

    tasks = []
    for block in blocks:
        try:
            escaped = _escape_bare_angles(block)
            # Reject DOCTYPE declarations to prevent entity expansion
            # attacks (billion-laughs). The _escape_bare_angles function
            # often neutralizes these, but not reliably in all cases.
            if "<!DOCTYPE" in block.upper():
                raise ET.ParseError("DOCTYPE declarations are not allowed in task blocks")
            root = ET.fromstring(escaped)
            task_data = {
                "type": root.attrib.get("type", "auto"),
                "tdd": root.attrib.get("tdd", "false").lower() == "true",
                "name": _get_text(root, "name"),
                "files": _get_text(root, "files"),
                "behavior": _get_text(root, "behavior"),
                "action": _get_text(root, "action"),
                "acceptance_criteria": _get_text(root, "acceptance_criteria"),
                "done": _get_text(root, "done"),
                "read_first": _get_text(root, "read_first"),
                "verify": _extract_verify(root),
            }
            tasks.append(task_data)
        except ET.ParseError:
            # Malformed task block - partial extraction per D-20
            tasks.append({"raw": block, "parse_error": True})

    return tasks


def _parse_acceptance_criteria(task_data: dict) -> list[AcceptanceCriterion]:
    """Parse acceptance criteria from task data.

    Sources (in priority order):
    1. acceptance_criteria element text
    2. behavior element text
    """
    criteria = []
    text = task_data.get("acceptance_criteria") or task_data.get("behavior") or ""

    if not text:
        return criteria

    # Split on newline-dash pattern (markdown list items)
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        # Strip leading dash or bullet
        line = re.sub(r"^[-*]\s*", "", line)
        # Strip leading "Test: " prefix from behavior items
        line = re.sub(r"^Test:\s*", "", line)
        if line:
            criteria.append(
                AcceptanceCriterion(description=line, verifiable=True)
            )

    return criteria


def parse_plan_file(
    plan_path: Path,
    project_slug: str,
    phase_num: str,
    raw_import_id: str,
) -> tuple[PlanNode, list[TaskNode], list[ParseWarning]]:
    """Parse a PLAN.md file into PlanNode + TaskNodes.

    Returns (PlanNode, list[TaskNode], list[ParseWarning]).
    """
    from datetime import datetime, timezone

    fm, body = read_frontmatter(plan_path)
    warnings: list[ParseWarning] = []

    # Normalize frontmatter values (research Pitfall 4)
    plan_num = str(fm.get("plan", "01")).zfill(2)
    depends_on = fm.get("depends_on") or []
    if depends_on is None:
        depends_on = []
    wave = int(fm.get("wave", 0) or 0)
    autonomous = bool(fm.get("autonomous", True))

    # Extract goal from <objective> section
    goal_match = _OBJECTIVE_RE.search(body)
    goal = ""
    if goal_match:
        # Take first paragraph
        goal_text = goal_match.group(1).strip()
        paragraphs = goal_text.split("\n\n")
        goal = paragraphs[0].strip()

    # Extract context from <context> section
    ctx_match = _CONTEXT_RE.search(body)
    context = ctx_match.group(1).strip() if ctx_match else ""

    # Build GSD extensions from frontmatter (D-06)
    gsd_data = {}
    for key in (
        "wave",
        "depends_on",
        "autonomous",
        "files_modified",
        "requirements",
        "must_haves",
        "type",
    ):
        val = fm.get(key)
        if key == "wave":
            gsd_data[key] = wave
        elif key == "depends_on":
            gsd_data[key] = depends_on
        elif key == "autonomous":
            gsd_data[key] = autonomous
        elif val is not None:
            gsd_data[key] = val

    # Extract tasks
    task_dicts = extract_tasks(body)

    # Create TaskNodes
    task_nodes: list[TaskNode] = []
    now = datetime.now(timezone.utc)

    for idx, td in enumerate(task_dicts):
        task_idx = f"{idx + 1:02d}"
        task_id = f"gsd-{project_slug}-task-{phase_num}-{plan_num}-{task_idx}"

        if td.get("parse_error"):
            # Malformed task - create partial TaskNode
            tn = TaskNode(
                id=task_id,
                title=f"Malformed Task {idx + 1}",
                schema_version=CURRENT_SCHEMA_VERSION,
                type="task",
                status="draft",
                source_tool="gsd",
                source_file=str(plan_path),
                imported_at=now,
                derived_from=raw_import_id,
                description="",
                extensions={
                    "tool": "gsd",
                    "data": {
                        "parse_error": True,
                        "raw": td.get("raw", ""),
                    },
                },
            )
            task_nodes.append(tn)
            warnings.append(
                ParseWarning(
                    code="gsd.malformed_task_block",
                    field="task",
                    severity="error",
                    message=f"Malformed XML in task block {idx + 1}",
                    source_excerpt=td.get("raw", "")[:200],
                )
            )
            continue

        criteria = _parse_acceptance_criteria(td)

        task_ext_data = {
            "task_type": td.get("type", "auto"),
            "tdd": td.get("tdd", False),
        }
        if td.get("files"):
            task_ext_data["files"] = td["files"]
        if td.get("verify"):
            task_ext_data["verify"] = td["verify"]
        if td.get("read_first"):
            task_ext_data["read_first"] = td["read_first"]
        if td.get("done"):
            task_ext_data["done"] = td["done"]

        tn = TaskNode(
            id=task_id,
            title=td.get("name") or f"Task {idx + 1}",
            schema_version=CURRENT_SCHEMA_VERSION,
            type="task",
            status="draft",
            goal="",  # GSD tasks have no separate goal; name maps to title
            source_tool="gsd",
            source_file=str(plan_path),
            imported_at=now,
            derived_from=raw_import_id,
            description=td.get("action") or "",
            acceptance_criteria=criteria,
            extensions={
                "tool": "gsd",
                "data": task_ext_data,
            },
        )
        task_nodes.append(tn)

    # Create PlanNode
    plan_id = f"gsd-{project_slug}-plan-{phase_num}-{plan_num}"
    plan_title = fm.get("title") or f"Plan {plan_num}"

    # Try to get title from first heading in body
    if plan_title == f"Plan {plan_num}":
        h1 = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
        if h1:
            plan_title = h1.group(1).strip()

    plan_node = PlanNode(
        id=plan_id,
        title=plan_title,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="plan",
        status="draft",
        goal=goal,
        context=context,
        source_tool="gsd",
        source_file=str(plan_path),
        imported_at=now,
        derived_from=raw_import_id,
        children=[tn.id for tn in task_nodes],
        depends_on=[str(d) for d in depends_on] if depends_on else [],
        extensions={
            "tool": "gsd",
            "data": gsd_data,
        },
    )

    # Warn about unmapped sections
    for section in _UNMAPPED_SECTIONS:
        pattern = re.compile(
            rf"<{section}\b[^>]*>.*?</{section}>", re.DOTALL
        )
        if pattern.search(body):
            warnings.append(
                ParseWarning(
                    code=f"gsd.unmapped_section.{section}",
                    field=f"unmapped.{section}",
                    severity="info",
                    message=f"PLAN.md section <{section}> not mapped to IR fields",
                )
            )

    return plan_node, task_nodes, warnings
