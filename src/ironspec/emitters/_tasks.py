"""tasks.md reconstruction from PhaseNodes + TaskNodes."""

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


def emit_tasks(
    phase_nodes: list,
    task_nodes: list,
    orphan_task_ids: list[str],
    nodes_by_id: dict,
    provenance_fn,
    spec_node=None,
) -> tuple[str, list[EmitWarning]]:
    """Build tasks.md content from PhaseNodes and TaskNodes.

    Produces: h1 title, ## Feature N: Title sections with checkbox task lists,
    optional ## Unassigned Tasks section for orphans, and provenance footer.

    Args:
        phase_nodes: List of PhaseNode instances, ordered by feature number.
        task_nodes: List of all TaskNode instances (used for lookup).
        orphan_task_ids: List of task IDs with no feature parent.
        nodes_by_id: Dict mapping node ID -> node for all nodes.
        provenance_fn: Callable that takes a node and returns provenance footer str.
        spec_node: SpecNode instance (used as provenance anchor if provided).

    Returns:
        Tuple of (markdown_content_str, list[EmitWarning]).
    """
    lines: list[str] = []
    warnings: list[EmitWarning] = []

    lines.append("# Implementation Tasks")
    lines.append("")

    # Build a task lookup for fast retrieval
    tasks_by_id = {t.id: t for t in task_nodes}

    # Emit orphan (unassigned) tasks FIRST so that position-based task IDs
    # assigned by the parser during re-parse match the original IDs.
    # (The original tasks.md has orphan tasks before any ## Feature heading,
    # and the parser assigns IDs in sequential file order.)
    orphan_nodes = [
        nodes_by_id[tid] for tid in orphan_task_ids if tid in nodes_by_id
    ]
    if orphan_nodes:
        lines.append("## Unassigned Tasks")
        lines.append("")
        for task in orphan_nodes:
            done = getattr(task, "status", "draft") == "done"
            check = "x" if done else " "
            lines.append(f"- [{check}] {task.title}")
        lines.append("")

    # Feature sections: group tasks by parent PhaseNode via children list
    for i, phase_node in enumerate(phase_nodes):
        data = _ext_data(phase_node)
        feature_num = data.get("feature_number", i + 1)

        # Collect task nodes that belong to this phase
        phase_task_nodes = []
        for child_id in phase_node.children:
            child = nodes_by_id.get(child_id)
            if child is not None and child.type == "task":
                phase_task_nodes.append(child)

        if not phase_task_nodes:
            # No tasks for this feature; skip section to keep output clean
            continue

        lines.append(f"## Feature {feature_num}: {phase_node.title}")
        lines.append("")

        for task in phase_task_nodes:
            task_data = _ext_data(task)
            done = getattr(task, "status", "draft") == "done"
            check = "x" if done else " "

            # Include task ID annotation if available in extensions
            task_id_label = task_data.get("task_id", "")
            if task_id_label:
                lines.append(f"- [{check}] [{task_id_label}] {task.title}")
            else:
                lines.append(f"- [{check}] {task.title}")

        lines.append("")

    # Provenance footer -- anchor on spec_node if available, else first phase_node
    anchor = spec_node if spec_node is not None else (phase_nodes[0] if phase_nodes else None)
    if anchor is not None:
        lines.append(provenance_fn(anchor).strip())
        lines.append("")

    return "\n".join(lines), warnings
