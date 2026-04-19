"""GSD emitter - reconstructs .planning/ directory from IR node tree.

Produces ROADMAP.md from SpecNode + PhaseNodes, and rich PLAN.md files
from PlanNode + TaskNodes. Auxiliary files (ContextNode, ResearchNode)
are routed to their owning phase directories.

Per EMIT-05, this emitter is read-only against input IR nodes.
"""

from __future__ import annotations

import copy
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from ironspec.emitters._plan import emit_plan
from ironspec.emitters._roadmap import emit_roadmap
from ironspec.io.frontmatter import write_frontmatter
from ironspec.models.warnings import EmitWarning


@dataclass
class EmitResult:
    """Result of an emit operation."""

    output_files: list[str] = field(default_factory=list)
    warnings: list[EmitWarning] = field(default_factory=list)
    success: bool = True


# Provenance footer template (D-14, EMIT-04, EMIT-06)
PROVENANCE_TEMPLATE = """
---
*IronSpec Provenance: source_tool={source_tool}, node={node_id}, schema={schema_version}*
"""


def build_provenance_footer(node) -> str:
    """Build provenance footer string for an emitted file."""
    source_tool = node.source_tool
    if hasattr(source_tool, "value"):
        source_tool = source_tool.value
    return PROVENANCE_TEMPLATE.format(
        source_tool=source_tool,
        node_id=node.id,
        schema_version=node.schema_version,
    )


def _ext_data(node) -> dict:
    """Extract extensions.data from a node, handling both dict and model forms."""
    ext = node.extensions
    if ext is None:
        return {}
    if isinstance(ext, dict):
        return ext.get("data", {})
    if hasattr(ext, "data"):
        return ext.data
    return {}


def _phase_slug(phase_node) -> str:
    """Derive phase directory slug from a PhaseNode."""
    data = _ext_data(phase_node)
    phase_num = data.get("phase_number", "01")
    slug = data.get("phase_slug", "")
    if not slug:
        slug = re.sub(r"[^a-z0-9]+", "-", phase_node.title.lower()).strip("-")
    return f"{phase_num}-{slug}"


def _is_raw_import(node) -> bool:
    """Check if node is a raw-import ContextNode."""
    if node.type != "context":
        return False
    data = _ext_data(node)
    return data.get("raw_import", False) is True


def _source_type_to_filename(source_type: str, phase_num: str, index: int = 0) -> str:
    """Map source_type to filename for auxiliary files."""
    mapping = {
        "context": f"{phase_num}-CONTEXT.md",
        "discussion_log": f"{phase_num}-DISCUSSION-LOG.md",
        "summary": f"{phase_num}-SUMMARY.md",
        "verification": f"{phase_num}-VERIFICATION.md",
        "validation": f"{phase_num}-VALIDATION.md",
        "uat": f"{phase_num}-UAT.md",
        "research": f"{phase_num}-RESEARCH.md",
    }
    return mapping.get(source_type, f"{phase_num}-{source_type.upper()}.md")


def emit_gsd(
    nodes: list,
    output_path: Path,
    overwrite: bool = False,
) -> EmitResult:
    """Emit IR nodes as a GSD .planning/ directory.

    Args:
        nodes: List of AnyIRNode instances.
        output_path: Target directory. .planning/ will be created under it.
        overwrite: If True, removes existing .planning/ first.

    Returns EmitResult with output_files, warnings, and success flag.
    """
    # EMIT-05: read-only guarantee via deep copy
    nodes = copy.deepcopy(nodes)

    result = EmitResult()
    planning = output_path / ".planning"

    if overwrite and planning.exists():
        # Safety check: refuse to delete if directory doesn't look like .planning/
        if not (planning / "phases").is_dir() and not (planning / "ROADMAP.md").is_file():
            raise ValueError(f"Refusing to delete {planning}: does not look like a .planning directory")
        shutil.rmtree(planning)

    if planning.exists():
        raise FileExistsError(f".planning/ already exists at {output_path}")

    planning.mkdir(parents=True)
    phases_dir = planning / "phases"
    phases_dir.mkdir()

    # Index nodes by type and ID
    nodes_by_id: dict[str, object] = {}
    spec_nodes = []
    phase_nodes = []
    plan_nodes = []
    task_nodes = []
    context_nodes = []
    research_nodes = []

    for n in nodes:
        nodes_by_id[n.id] = n
        if _is_raw_import(n):
            continue  # Skip raw imports
        if n.type == "spec":
            spec_nodes.append(n)
        elif n.type == "phase":
            phase_nodes.append(n)
        elif n.type == "plan":
            plan_nodes.append(n)
        elif n.type == "task":
            task_nodes.append(n)
        elif n.type == "context":
            context_nodes.append(n)
        elif n.type == "research":
            research_nodes.append(n)

    # Build task lookup: task_id -> TaskNode
    tasks_by_id = {t.id: t for t in task_nodes}

    # Emit ROADMAP.md from SpecNode + PhaseNodes
    if spec_nodes:
        spec = spec_nodes[0]
        roadmap_path = planning / "ROADMAP.md"
        roadmap_content = emit_roadmap(spec, phase_nodes)
        roadmap_content += build_provenance_footer(spec)
        roadmap_path.write_text(roadmap_content, encoding="utf-8")
        result.output_files.append(str(roadmap_path))

        # Warn about inexpressible fields
        if spec.in_scope:
            result.warnings.append(EmitWarning(
                code="gsd.inexpressible_field",
                field="in_scope",
                severity="info",
                message="SpecNode.in_scope has no GSD ROADMAP.md equivalent",
            ))
        if spec.out_of_scope:
            result.warnings.append(EmitWarning(
                code="gsd.inexpressible_field",
                field="out_of_scope",
                severity="info",
                message="SpecNode.out_of_scope has no GSD ROADMAP.md equivalent",
            ))

        # Warn if SpecNode.acceptance_criteria includes criteria from phases
        # that don't have directories (they can't be round-tripped because
        # the emitter only writes Phase Details for existing PhaseNodes)
        spec_criteria_count = len(spec.acceptance_criteria) if spec.acceptance_criteria else 0
        phase_criteria_count = sum(
            len(pn.acceptance_criteria) for pn in phase_nodes if pn.acceptance_criteria
        )
        if spec_criteria_count > phase_criteria_count:
            result.warnings.append(EmitWarning(
                code="gsd.acceptance_criteria_truncated",
                field="acceptance_criteria",
                severity="info",
                message=(
                    f"SpecNode has {spec_criteria_count} criteria but only "
                    f"{phase_criteria_count} can be round-tripped from "
                    f"{len(phase_nodes)} existing phase directories"
                ),
            ))

    # Build plan lookup by phase: phase_id -> [PlanNode]
    plans_by_phase: dict[str, list] = {}
    for pn in phase_nodes:
        plans_for_phase = []
        for child_id in pn.children:
            child = nodes_by_id.get(child_id)
            if child and child.type == "plan":
                plans_for_phase.append(child)
        plans_by_phase[pn.id] = plans_for_phase

    # Build context/research lookup by phase
    ctx_by_phase: dict[str, list] = {}
    res_by_phase: dict[str, list] = {}
    for pn in phase_nodes:
        ctx_list = []
        res_list = []
        for child_id in pn.children:
            child = nodes_by_id.get(child_id)
            if child is None:
                continue
            if child.type == "context" and not _is_raw_import(child):
                ctx_list.append(child)
            elif child.type == "research":
                res_list.append(child)
        ctx_by_phase[pn.id] = ctx_list
        res_by_phase[pn.id] = res_list

    # Emit phase directories
    for pn in sorted(phase_nodes, key=lambda p: _ext_data(p).get("phase_number", "00")):
        slug = _phase_slug(pn)
        phase_dir = phases_dir / slug
        phase_dir.mkdir(parents=True, exist_ok=True)

        phase_num = _ext_data(pn).get("phase_number", "01")

        # Emit PLAN.md files
        for plan in plans_by_phase.get(pn.id, []):
            plan_tasks = []
            for child_id in plan.children:
                t = tasks_by_id.get(child_id)
                if t:
                    plan_tasks.append(t)

            plan_content, plan_warnings = emit_plan(plan, plan_tasks, phase_num)
            plan_content += build_provenance_footer(plan)
            result.warnings.extend(plan_warnings)

            # Derive plan filename
            plan_data = _ext_data(plan)
            plan_num = str(plan_data.get("wave", "01")).zfill(2)
            # Try to get plan number from extensions
            gsd_plan_num = plan.id.split("-")[-1] if "-" in plan.id else "01"
            plan_filename = f"{phase_num}-{gsd_plan_num}-PLAN.md"
            plan_path = phase_dir / plan_filename
            plan_path.write_text(plan_content, encoding="utf-8")
            result.output_files.append(str(plan_path))

        # Track emitted filenames to detect collisions
        emitted_filenames: set[str] = set()

        # Emit auxiliary context files
        for ctx in ctx_by_phase.get(pn.id, []):
            source_type = _ext_data(ctx).get("source_type", "context")
            # Preserve original filename if available (Bug 2 + Bug 4 fix)
            if ctx.source_file:
                filename = Path(ctx.source_file).name
            else:
                filename = _source_type_to_filename(source_type, phase_num)
            # Deduplicate filename to avoid silent overwrites
            if filename in emitted_filenames:
                stem = Path(filename).stem
                suffix = Path(filename).suffix
                counter = 2
                while f"{stem}-{counter}{suffix}" in emitted_filenames:
                    counter += 1
                filename = f"{stem}-{counter}{suffix}"
            emitted_filenames.add(filename)
            ctx_path = phase_dir / filename

            body = getattr(ctx, "content", "")
            body_with_footer = "\n" + body + build_provenance_footer(ctx)
            write_frontmatter(ctx_path, {"title": ctx.title}, body_with_footer)
            result.output_files.append(str(ctx_path))

        # Emit research files
        for rn in res_by_phase.get(pn.id, []):
            source_type = _ext_data(rn).get("source_type", "research")
            # Preserve original filename if available
            if rn.source_file:
                filename = Path(rn.source_file).name
            else:
                filename = _source_type_to_filename(source_type, phase_num)
            # Deduplicate filename to avoid silent overwrites
            if filename in emitted_filenames:
                stem = Path(filename).stem
                suffix = Path(filename).suffix
                counter = 2
                while f"{stem}-{counter}{suffix}" in emitted_filenames:
                    counter += 1
                filename = f"{stem}-{counter}{suffix}"
            emitted_filenames.add(filename)
            rn_path = phase_dir / filename

            body = getattr(rn, "content", "")
            domain = getattr(rn, "domain", "")
            body_with_footer = "\n" + body + build_provenance_footer(rn)
            fm = {"title": rn.title, "domain": domain}
            write_frontmatter(rn_path, fm, body_with_footer)
            result.output_files.append(str(rn_path))

    # D-05: Emit ConstitutionNode as GSD convention file
    constitution_nodes = [n for n in nodes if n.type == "constitution"]
    if constitution_nodes:
        from ironspec.emitters._conventions_emit import emit_conventions
        const_node = constitution_nodes[0]
        const_content, const_warnings = emit_conventions(const_node, build_provenance_footer)
        result.warnings.extend(const_warnings)
        if const_content:
            codebase_dir = planning / "codebase"
            codebase_dir.mkdir(parents=True, exist_ok=True)
            conv_path = codebase_dir / "CONVENTIONS.md"
            conv_path.write_text(const_content, encoding="utf-8")
            result.output_files.append(str(conv_path))

    return result
