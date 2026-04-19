"""technical-plan.md reconstruction from PhaseNode constraints + extensions."""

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


def emit_technical_plan(
    phase_nodes: list,
    provenance_fn,
    spec_node=None,
) -> tuple[str, list[EmitWarning]]:
    """Build technical-plan.md content from PhaseNode constraints.

    Collects constraints from all PhaseNodes (deduplicated, order-preserving),
    emits a ## Constraints section, and optionally emits stack/architecture
    sections from extensions.data.

    Args:
        phase_nodes: List of PhaseNode instances.
        provenance_fn: Callable that takes a node and returns provenance footer str.
        spec_node: SpecNode instance (used as provenance anchor if provided).

    Returns:
        Tuple of (markdown_content_str, list[EmitWarning]).
    """
    lines: list[str] = []
    warnings: list[EmitWarning] = []

    lines.append("# Technical Plan")
    lines.append("")

    # Collect constraints from all PhaseNodes, deduplicate preserving order
    seen: set[str] = set()
    all_constraints: list[str] = []
    for phase_node in phase_nodes:
        for constraint in (phase_node.constraints or []):
            if constraint not in seen:
                seen.add(constraint)
                all_constraints.append(constraint)

    if not all_constraints:
        warnings.append(EmitWarning(
            code="speckit.emit.no_constraints",
            field="constraints",
            severity="info",
            message="No constraints to emit to technical-plan.md",
        ))
    else:
        lines.append("## Constraints")
        lines.append("")
        for constraint in all_constraints:
            lines.append(f"- {constraint}")
        lines.append("")

    # Stack / Architecture sections from extensions.data if present
    stack_sections: dict[str, str] = {}
    for phase_node in phase_nodes:
        data = _ext_data(phase_node)
        stack = data.get("stack", "")
        architecture = data.get("architecture", "")
        if stack and "stack" not in stack_sections:
            stack_sections["stack"] = stack
        if architecture and "architecture" not in stack_sections:
            stack_sections["architecture"] = architecture

    if stack_sections.get("stack"):
        lines.append("## Stack")
        lines.append("")
        lines.append(stack_sections["stack"].strip())
        lines.append("")

    if stack_sections.get("architecture"):
        lines.append("## Architecture")
        lines.append("")
        lines.append(stack_sections["architecture"].strip())
        lines.append("")

    # Provenance footer -- anchor on spec_node if available, else first phase_node
    anchor = spec_node if spec_node is not None else (phase_nodes[0] if phase_nodes else None)
    if anchor is not None:
        lines.append(provenance_fn(anchor).strip())
        lines.append("")

    return "\n".join(lines), warnings
