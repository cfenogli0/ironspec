"""SpecKit emitter - reconstructs .specify/ directory from IR node tree.

Produces specification.md, constitution.md (if ConstitutionNode present),
technical-plan.md, and tasks.md (if TaskNodes present).

Per EMIT-05, this emitter is read-only against input IR nodes.
"""

from __future__ import annotations

import copy
import shutil
from pathlib import Path

from ironspec.emitters._constitution import emit_constitution
from ironspec.emitters._specification import emit_specification
from ironspec.emitters._tasks import emit_tasks
from ironspec.emitters._technical_plan import emit_technical_plan
from ironspec.emitters.gsd import (
    EmitResult,
    _ext_data,
    _is_raw_import,
    build_provenance_footer,
)
from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.warnings import EmitWarning


def emit_speckit(
    nodes: list,
    output_path: Path,
    overwrite: bool = False,
) -> EmitResult:
    """Emit IR nodes as a SpecKit .specify/ directory.

    Args:
        nodes: List of AnyIRNode instances.
        output_path: Target directory. .specify/ will be created under it.
        overwrite: If True, removes existing .specify/ first.

    Returns EmitResult with output_files, warnings, and success flag.
    """
    # EMIT-05: read-only guarantee via deep copy
    nodes = copy.deepcopy(nodes)

    result = EmitResult()
    specify_dir = output_path / ".specify"

    if overwrite and specify_dir.exists():
        shutil.rmtree(specify_dir)

    if specify_dir.exists():
        raise FileExistsError(f".specify/ already exists at {output_path}")

    specify_dir.mkdir(parents=True)

    # Index nodes by type and ID, skipping raw imports
    nodes_by_id: dict[str, object] = {}
    spec_nodes = []
    phase_nodes = []
    constitution_nodes = []
    task_nodes = []

    for n in nodes:
        nodes_by_id[n.id] = n
        if _is_raw_import(n):
            continue
        if n.type == "spec":
            spec_nodes.append(n)
        elif n.type == "phase":
            phase_nodes.append(n)
        elif n.type == "constitution":
            constitution_nodes.append(n)
        elif n.type == "task":
            task_nodes.append(n)

    # Require a SpecNode to emit
    if not spec_nodes:
        result.success = False
        result.warnings.append(EmitWarning(
            code="speckit.emit.no_spec_node",
            field="spec",
            severity="error",
            message="No SpecNode found in input nodes; cannot emit .specify/ directory",
        ))
        return result

    spec_node = spec_nodes[0]

    # Resolve phase_nodes from spec_node.children, maintaining order
    ordered_phase_ids = [cid for cid in spec_node.children if cid in nodes_by_id
                         and nodes_by_id[cid].type == "phase"]
    if ordered_phase_ids:
        ordered_phases = [nodes_by_id[pid] for pid in ordered_phase_ids]
    else:
        # Fall back to all phase_nodes sorted by feature_number extension
        ordered_phases = sorted(
            phase_nodes,
            key=lambda p: _ext_data(p).get("feature_number", 999),
        )

    # Resolve constitution_node from spec_node.children (first match)
    constitution_node = None
    for cid in spec_node.children:
        child = nodes_by_id.get(cid)
        if child is not None and child.type == "constitution":
            constitution_node = child
            break
    # Fall back to any constitution node from the flat list
    if constitution_node is None and constitution_nodes:
        constitution_node = constitution_nodes[0]

    # Collect all task nodes (phase children + orphans)
    phase_task_ids: set[str] = set()
    for phase_node in ordered_phases:
        for cid in phase_node.children:
            child = nodes_by_id.get(cid)
            if child is not None and child.type == "task":
                phase_task_ids.add(cid)

    # Orphan task IDs: tasks not referenced by any phase
    orphan_task_ids = [t.id for t in task_nodes if t.id not in phase_task_ids]

    # ----------------------------------------------------------------
    # Emit specification.md
    # ----------------------------------------------------------------
    spec_content = emit_specification(spec_node, ordered_phases, build_provenance_footer)
    spec_path = specify_dir / "specification.md"
    write_frontmatter(spec_path, {"title": spec_node.title}, "\n" + spec_content)
    result.output_files.append(str(spec_path))

    # ----------------------------------------------------------------
    # Emit constitution.md (only if ConstitutionNode present)
    # ----------------------------------------------------------------
    if constitution_node is not None:
        const_content, const_warnings = emit_constitution(
            constitution_node, build_provenance_footer
        )
        result.warnings.extend(const_warnings)
        const_path = specify_dir / "constitution.md"
        write_frontmatter(
            const_path,
            {"title": constitution_node.title or "Project Constitution"},
            "\n" + const_content,
        )
        result.output_files.append(str(const_path))

    # ----------------------------------------------------------------
    # Emit technical-plan.md
    # ----------------------------------------------------------------
    tech_content, tech_warnings = emit_technical_plan(
        ordered_phases, build_provenance_footer, spec_node
    )
    result.warnings.extend(tech_warnings)
    tech_path = specify_dir / "technical-plan.md"
    tech_path.write_text(tech_content, encoding="utf-8")
    result.output_files.append(str(tech_path))

    # ----------------------------------------------------------------
    # Emit tasks.md (only if TaskNodes exist)
    # ----------------------------------------------------------------
    if task_nodes or orphan_task_ids:
        tasks_content, tasks_warnings = emit_tasks(
            ordered_phases,
            task_nodes,
            orphan_task_ids,
            nodes_by_id,
            build_provenance_footer,
            spec_node,
        )
        result.warnings.extend(tasks_warnings)
        tasks_path = specify_dir / "tasks.md"
        tasks_path.write_text(tasks_content, encoding="utf-8")
        result.output_files.append(str(tasks_path))

    return result
