"""PLAN.md reconstruction from PlanNode + TaskNodes (D-19).

Produces frontmatter (phase, plan, type, wave, depends_on, autonomous,
files_modified, requirements, must_haves) and body with objective,
context, and XML task blocks.
"""

from __future__ import annotations

import io

from ruamel.yaml import YAML

from ironspec.models.warnings import EmitWarning

_yaml = YAML()
_yaml.preserve_quotes = True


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


def emit_plan(plan_node, task_nodes: list, phase_num: str) -> tuple[str, list[EmitWarning]]:
    """Build PLAN.md content from a PlanNode and its TaskNodes.

    Returns (content_string, list[EmitWarning]).
    """
    warnings: list[EmitWarning] = []
    lines: list[str] = []

    # Build frontmatter
    data = _ext_data(plan_node)
    fm: dict = {}

    # Phase string from extensions or derive
    fm["phase"] = data.get("type", "execute")
    # Use actual phase reference
    if plan_node.source_file:
        # Try to extract phase from source_file path
        pass

    gsd_data = data
    plan_num = plan_node.id.split("-")[-1] if "-" in plan_node.id else "01"

    fm["phase"] = f"{phase_num}-{_ext_data(plan_node).get('phase_slug', 'phase')}"
    # Prefer the original phase from extensions if available
    if "phase" in data and isinstance(data.get("phase"), str) and not data["phase"].startswith("{"):
        pass  # Already set above

    # Reconstruct GSD frontmatter from extensions.gsd
    fm["phase"] = gsd_data.get("phase_slug", f"{phase_num}")
    fm["plan"] = plan_num
    fm["type"] = gsd_data.get("type", "execute")
    fm["wave"] = gsd_data.get("wave", 1)
    fm["depends_on"] = gsd_data.get("depends_on", [])
    fm["autonomous"] = gsd_data.get("autonomous", True)

    if gsd_data.get("files_modified"):
        fm["files_modified"] = gsd_data["files_modified"]
    if gsd_data.get("requirements"):
        fm["requirements"] = gsd_data["requirements"]
    if gsd_data.get("must_haves"):
        fm["must_haves"] = gsd_data["must_haves"]

    # Check if extensions are missing (generate warning)
    if not plan_node.extensions:
        warnings.append(EmitWarning(
            code="gsd.missing_extensions",
            field="extensions",
            severity="info",
            message="PlanNode has no extensions; defaulting wave=1, depends_on=[], autonomous=true",
        ))

    # Write frontmatter
    stream = io.StringIO()
    _yaml.dump(fm, stream)
    yaml_str = stream.getvalue()
    lines.append("---")
    lines.append(yaml_str.rstrip())
    lines.append("---")
    lines.append("")

    # Plan title heading (parser extracts title from h1, so emit it back)
    if plan_node.title and plan_node.title != f"Plan {plan_num}":
        lines.append(f"# {plan_node.title}")
        lines.append("")

    # Objective
    if plan_node.goal:
        lines.append("<objective>")
        lines.append(plan_node.goal)
        lines.append("</objective>")
        lines.append("")

    # Context
    if plan_node.context:
        lines.append("<context>")
        lines.append(plan_node.context)
        lines.append("</context>")
        lines.append("")

    # Tasks
    if task_nodes:
        lines.append("<tasks>")
        lines.append("")

        for tn in task_nodes:
            task_data = _ext_data(tn)
            task_type = task_data.get("task_type", "auto")
            tdd = task_data.get("tdd", False)

            attrs = f'type="{task_type}"'
            if tdd:
                attrs += f' tdd="true"'

            lines.append(f"<task {attrs}>")
            lines.append(f"  <name>{tn.title}</name>")

            if task_data.get("files"):
                # Put closing tag on its own line for multiline content
                lines.append(f"  <files>")
                lines.append(f"    {task_data['files']}")
                lines.append(f"  </files>")

            if task_data.get("read_first"):
                lines.append(f"  <read_first>")
                lines.append(f"    {task_data['read_first']}")
                lines.append(f"  </read_first>")

            if tn.description:
                lines.append(f"  <action>")
                lines.append(f"    {tn.description}")
                lines.append(f"  </action>")

            if task_data.get("verify"):
                verify = task_data["verify"]
                lines.append("  <verify>")
                if isinstance(verify, dict) and verify.get("automated"):
                    lines.append(f"    <automated>")
                    lines.append(f"      {verify['automated']}")
                    lines.append(f"    </automated>")
                lines.append("  </verify>")

            if tn.acceptance_criteria:
                lines.append("  <acceptance_criteria>")
                for ac in tn.acceptance_criteria:
                    desc = ac.description if hasattr(ac, "description") else str(ac)
                    lines.append(f"    - {desc}")
                lines.append("  </acceptance_criteria>")

                # Warn about non-verifiable criteria
                for ac in tn.acceptance_criteria:
                    if hasattr(ac, "verifiable") and not ac.verifiable:
                        warnings.append(EmitWarning(
                            code="gsd.non_verifiable_criterion",
                            field="acceptance_criteria",
                            severity="warn",
                            message=f"Non-verifiable criterion emitted: {ac.description[:50]}",
                        ))

            if task_data.get("done"):
                lines.append(f"  <done>")
                lines.append(f"    {task_data['done']}")
                lines.append(f"  </done>")

            lines.append("</task>")
            lines.append("")

        lines.append("</tasks>")
        lines.append("")

    return "\n".join(lines), warnings
