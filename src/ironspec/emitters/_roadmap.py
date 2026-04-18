"""ROADMAP.md reconstruction from SpecNode + PhaseNodes (D-18)."""

from __future__ import annotations

import re


def emit_roadmap(spec_node, phase_nodes: list) -> str:
    """Build ROADMAP.md content from SpecNode and PhaseNodes.

    Produces: h1 title, Overview, Phases checkbox list, Phase Details,
    and Progress table.
    """
    lines: list[str] = []

    # Title
    lines.append(f"# {spec_node.title}")
    lines.append("")

    # Overview
    if spec_node.context:
        lines.append("## Overview")
        lines.append("")
        # Extract just the overview part (before "Milestones:")
        overview = spec_node.context
        if "Milestones:" in overview:
            overview = overview.split("Milestones:")[0].strip()
        lines.append(overview)
        lines.append("")

    # Milestones (from context)
    if spec_node.context and "Milestones:" in spec_node.context:
        lines.append("## Milestones")
        lines.append("")
        ms_text = spec_node.context.split("Milestones:\n", 1)
        if len(ms_text) > 1:
            lines.append(ms_text[1].strip())
            lines.append("")

    # Phases list
    lines.append("## Phases")
    lines.append("")

    sorted_phases = sorted(
        phase_nodes,
        key=lambda p: _phase_number(p),
    )

    for pn in sorted_phases:
        data = _ext_data(pn)
        phase_num = data.get("phase_number", "01")
        status = pn.status
        done = status == "done"
        check = "x" if done else " "
        desc = ""
        if pn.goal:
            desc = f" - {pn.goal[:100]}"
        lines.append(f"- [{check}] **Phase {phase_num}: {pn.title}**{desc}")

    lines.append("")

    # Phase Details
    lines.append("## Phase Details")
    lines.append("")

    for pn in sorted_phases:
        data = _ext_data(pn)
        phase_num = data.get("phase_number", "01")
        lines.append(f"### Phase {phase_num}: {pn.title}")
        lines.append("")

        # Always write **Goal** so the parser can distinguish an empty goal
        # from a missing goal field (prevents regex bleed across sections)
        lines.append(f"**Goal** {pn.goal}" if pn.goal else "**Goal**")

        if pn.depends_on:
            lines.append(f"**Depends on** {', '.join(pn.depends_on)}")

        if pn.acceptance_criteria:
            lines.append("**Success Criteria**")
            for i, ac in enumerate(pn.acceptance_criteria):
                desc = ac.description if hasattr(ac, "description") else str(ac)
                lines.append(f"  {i + 1}. {desc}")

        lines.append("")

    # Progress table
    lines.append("## Progress")
    lines.append("")
    lines.append("| Phase | Status |")
    lines.append("|-------|--------|")
    for pn in sorted_phases:
        data = _ext_data(pn)
        phase_num = data.get("phase_number", "01")
        lines.append(f"| Phase {phase_num}: {pn.title} | {pn.status} |")
    lines.append("")

    return "\n".join(lines)


def _ext_data(node) -> dict:
    """Extract extensions.data."""
    ext = node.extensions
    if ext is None:
        return {}
    if isinstance(ext, dict):
        return ext.get("data", {})
    if hasattr(ext, "data"):
        return ext.data
    return {}


def _phase_number(node) -> str:
    """Get phase number for sorting."""
    data = _ext_data(node)
    return data.get("phase_number", "00")
