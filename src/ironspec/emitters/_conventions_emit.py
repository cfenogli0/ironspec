"""ConstitutionNode to GSD convention file emission."""

from __future__ import annotations

from ironspec.models.warnings import EmitWarning


def emit_conventions(
    constitution_node,
    provenance_fn,
) -> tuple[str, list[EmitWarning]]:
    """Build CONVENTIONS.md content from a ConstitutionNode.

    Groups principles by '{Heading}: {text}' prefix. Principles without a
    colon-separated prefix are grouped under 'General'. Constraints from
    IRNode.constraints are emitted in a '## Constraints' section.

    Args:
        constitution_node: ConstitutionNode instance.
        provenance_fn: Callable taking a node and returning a provenance footer str.

    Returns:
        Tuple of (markdown_content_str, list[EmitWarning]).
        On empty principles: returns ("", [warning]).
    """
    warnings: list[EmitWarning] = []
    principles = list(constitution_node.principles or [])

    if not principles:
        warnings.append(EmitWarning(
            code="gsd.emit.empty_constitution",
            field="principles",
            severity="info",
            message="ConstitutionNode has no principles; CONVENTIONS.md not written",
        ))
        return "", warnings

    # Group principles by heading prefix.
    # A principle like "Code Review: All PRs require review" -> heading "Code Review"
    # A principle without a colon -> heading "General"
    groups: dict[str, list[str]] = {}
    # Use a list to preserve insertion order of headings (Python 3.7+ dicts are ordered)
    heading_order: list[str] = []

    for principle in principles:
        if ": " in principle:
            heading, text = principle.split(": ", 1)
            heading = heading.strip()
            text = text.strip()
        else:
            heading = "General"
            text = principle.strip()

        if heading not in groups:
            groups[heading] = []
            heading_order.append(heading)
        groups[heading].append(text)

    # Build markdown
    title = constitution_node.title or "Project Conventions"
    lines: list[str] = [f"# {title}", ""]

    for heading in heading_order:
        lines.append(f"## {heading}")
        lines.append("")
        for text in groups[heading]:
            lines.append(f"- {text}")
        lines.append("")

    # Constraints section (from IRNode.constraints)
    constraints = list(getattr(constitution_node, "constraints", []) or [])
    if constraints:
        lines.append("## Constraints")
        lines.append("")
        for constraint in constraints:
            lines.append(f"- {constraint}")
        lines.append("")

    # Provenance footer
    lines.append(provenance_fn(constitution_node).strip())
    lines.append("")

    return "\n".join(lines), warnings
