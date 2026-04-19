"""specification.md reconstruction from SpecNode + PhaseNodes."""

from __future__ import annotations

from ironspec.models.warnings import EmitWarning


def _ext_data(node) -> dict:
    """Extract extensions.data from a node."""
    ext = node.extensions
    if ext is None:
        return {}
    if isinstance(ext, dict):
        return ext.get("data", {})
    if hasattr(ext, "data"):
        return ext.data
    return {}


def emit_specification(spec_node, phase_nodes: list, provenance_fn) -> str:
    """Build specification.md content from SpecNode and PhaseNodes.

    Produces: h1 title, optional overview paragraph, Feature sections with
    acceptance criteria and scope subsections, and provenance footer.

    Args:
        spec_node: SpecNode instance.
        phase_nodes: List of PhaseNode instances, ordered by feature number.
        provenance_fn: Callable that takes a node and returns provenance footer str.

    Returns:
        Markdown content string (no frontmatter -- caller handles frontmatter).
    """
    lines: list[str] = []
    warnings: list[EmitWarning] = []

    # Title
    lines.append(f"# {spec_node.title}")
    lines.append("")

    # Top-level context / overview paragraph
    if spec_node.context:
        lines.append(spec_node.context.strip())
        lines.append("")

    # Feature sections
    for i, phase_node in enumerate(phase_nodes):
        data = _ext_data(phase_node)
        # Use stored feature_number if available; fall back to 1-indexed position
        feature_num = data.get("feature_number", i + 1)

        # Parser-compatible heading format (Pitfall 4 in RESEARCH.md)
        lines.append(f"## Feature {feature_num}: {phase_node.title}")
        lines.append("")

        if phase_node.goal:
            lines.append(phase_node.goal.strip())
            lines.append("")

        # Background section -- only if context differs from goal and is non-empty
        if phase_node.context and phase_node.context.strip() != phase_node.goal.strip():
            lines.append("### Background")
            lines.append("")
            lines.append(phase_node.context.strip())
            lines.append("")

        # Acceptance Criteria
        if phase_node.acceptance_criteria:
            lines.append("### Acceptance Criteria")
            lines.append("")
            for ac in phase_node.acceptance_criteria:
                desc = ac.description if hasattr(ac, "description") else str(ac)
                # Always emit unchecked ([ ]) regardless of verifiable status,
                # matching SpecKit source format
                lines.append(f"- [ ] {desc}")
            lines.append("")

        # In Scope
        if phase_node.in_scope:
            lines.append("### In Scope")
            lines.append("")
            for item in phase_node.in_scope:
                lines.append(f"- {item}")
            lines.append("")

        # Out of Scope
        if phase_node.out_of_scope:
            lines.append("### Out of Scope")
            lines.append("")
            for item in phase_node.out_of_scope:
                lines.append(f"- {item}")
            lines.append("")

    # Provenance footer
    lines.append(provenance_fn(spec_node).strip())
    lines.append("")

    return "\n".join(lines)
