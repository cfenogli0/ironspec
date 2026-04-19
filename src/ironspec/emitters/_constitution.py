"""constitution.md reconstruction from ConstitutionNode."""

from __future__ import annotations

from ironspec.models.warnings import EmitWarning


def emit_constitution(constitution_node, provenance_fn) -> tuple[str, list[EmitWarning]]:
    """Build constitution.md content from a ConstitutionNode.

    Produces: h1 title, ## Core Principles numbered list, optional ## Constraints
    section, and provenance footer.

    Args:
        constitution_node: ConstitutionNode instance.
        provenance_fn: Callable that takes a node and returns provenance footer str.

    Returns:
        Tuple of (markdown_content_str, list[EmitWarning]).
    """
    lines: list[str] = []
    warnings: list[EmitWarning] = []

    title = constitution_node.title or "Project Constitution"
    lines.append(f"# {title}")
    lines.append("")

    # Core Principles
    lines.append("## Core Principles")
    lines.append("")

    principles = constitution_node.principles or []
    if not principles:
        warnings.append(EmitWarning(
            code="speckit.emit.empty_constitution",
            field="principles",
            severity="info",
            message="ConstitutionNode has no principles",
        ))
    else:
        for i, principle in enumerate(principles, start=1):
            lines.append(f"{i}. {principle}")
        lines.append("")

    # Constraints section (from IRNode.constraints field)
    constraints = getattr(constitution_node, "constraints", []) or []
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
