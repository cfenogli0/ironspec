"""ROADMAP.md extraction helpers for the GSD parser."""

from __future__ import annotations

import re


def extract_overview(body: str) -> str:
    """Extract overview section from ROADMAP.md body."""
    # Look for ## Overview heading
    match = re.search(
        r"##\s+Overview\s*\n(.*?)(?=\n##\s|\Z)", body, re.DOTALL
    )
    if match:
        return match.group(1).strip()
    # Fallback: take text before first ## heading
    match = re.search(r"^(.*?)(?=\n##\s)", body, re.DOTALL)
    if match:
        text = match.group(1).strip()
        if text:
            return text
    return ""


def extract_milestones(body: str) -> str:
    """Extract milestones section from ROADMAP.md body."""
    match = re.search(
        r"##\s+Milestones?\s*\n(.*?)(?=\n##\s|\Z)", body, re.DOTALL
    )
    return match.group(1).strip() if match else ""


def extract_phases_from_roadmap(roadmap_text: str) -> list[dict]:
    """Extract phase entries from ROADMAP.md.

    Handles two common formats:
    1. List items: - [x] **Phase N: Title** - Description
    2. Heading + detail blocks under ### Phase N: Title
    """
    phases: list[dict] = []

    # Pattern 1: Phase list items
    list_pattern = re.compile(
        r"-\s*\[([x ])\]\s*\*\*Phase\s+([\d.]+):\s*(.+?)\*\*"
        r"\s*[-:]?\s*(.*?)(?=\n-\s*\[|\n\n|\n##|\Z)",
        re.DOTALL,
    )

    for match in list_pattern.finditer(roadmap_text):
        done = match.group(1) == "x"
        phase_num = match.group(2)
        title = match.group(3).strip()
        description = match.group(4).strip()
        phases.append(
            {
                "number": phase_num,
                "title": title,
                "status": "done" if done else "draft",
                "description": description,
            }
        )

    # Pattern 2: Phase detail blocks under ### Phase N: Title
    detail_pattern = re.compile(
        r"###\s*Phase\s+([\d.]+):\s*(.+?)\n"
        r"(.*?)(?=\n###\s*Phase|\n##[^#]|\Z)",
        re.DOTALL,
    )

    for match in detail_pattern.finditer(roadmap_text):
        phase_num = match.group(1)
        title = match.group(2).strip()
        body = match.group(3).strip()

        goal = _extract_field(body, "Goal")
        depends = _extract_field(body, "Depends on")
        requirements = _extract_field(body, "Requirements")
        success_criteria = _extract_success_criteria(body)
        plans_info = _extract_field(body, "Plans")

        # Find or update existing phase entry
        existing = next((p for p in phases if p["number"] == phase_num), None)
        if existing:
            existing.update(
                {
                    "goal": goal,
                    "depends_on": depends,
                    "requirements": requirements,
                    "success_criteria": success_criteria,
                    "plans": plans_info,
                    "detail_body": body,
                }
            )
        else:
            phases.append(
                {
                    "number": phase_num,
                    "title": title,
                    "goal": goal,
                    "depends_on": depends,
                    "requirements": requirements,
                    "success_criteria": success_criteria,
                    "plans": plans_info,
                    "detail_body": body,
                }
            )

    return phases


def _extract_field(body: str, field_name: str) -> str | None:
    """Extract a **Field**: value line from a phase detail block."""
    pattern = re.compile(
        rf"\*\*{field_name}\*\*\s*:?\s*(.*?)(?=\n\*\*|\n>|\n##|\Z)",
        re.DOTALL,
    )
    match = pattern.search(body)
    if not match:
        return None
    value = match.group(1).strip()
    return value if value else None


def _extract_success_criteria(body: str) -> list[str]:
    """Extract numbered success criteria from a phase detail block."""
    pattern = re.compile(
        r"\*\*Success Criteria\*\*.*?\n((?:\s+\d+\..+\n?)+)",
        re.DOTALL,
    )
    match = pattern.search(body)
    if not match:
        return []
    lines = match.group(1).strip().split("\n")
    criteria = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue
        if not re.match(r"^\d+\.\s", stripped):
            break
        criteria.append(re.sub(r"^\d+\.\s*", "", stripped).strip())
    return criteria


def _pad_phase_number(num: str) -> str:
    """Pad phase number with leading zeros. Handles decimals like 3.1 -> 03.1."""
    if "." in num:
        parts = num.split(".", 1)
        return f"{int(parts[0]):02d}.{parts[1]}"
    return f"{int(num):02d}"
