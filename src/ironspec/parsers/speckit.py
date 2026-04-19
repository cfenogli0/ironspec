"""SpecKit parser - walks .specify/ directory and produces IR node tree."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    ConstitutionNode,
    ContextNode,
    PhaseNode,
    SpecNode,
    TaskNode,
)
from ironspec.models.warnings import AcceptanceCriterion, ParseWarning
from ironspec.parsers._constitution import parse_constitution
from ironspec.parsers._registry import Registry, file_checksum
from ironspec.parsers._specification import (
    extract_acceptance_criteria,
    extract_features,
    extract_preamble,
    extract_scope,
)
from ironspec.parsers._tasks import correlate_tasks, parse_tasks
from ironspec.parsers._technical_plan import extract_constraints


def detect_speckit(root: Path) -> dict:
    """Check if root is a SpecKit project.

    High confidence: .specify/ or .speckit/ exists AND specification.md exists
    AND at least 2 of {constitution.md, technical-plan.md, tasks.md} present.

    Low confidence: specify dir exists AND specification.md exists but fewer
    than 2 other expected files.

    None: no .specify/ or .speckit/ directory.

    Returns:
        {"tool": "speckit", "confidence": "high"|"low"|"none", "directory": str}
    """
    # Prefer .specify/ over .speckit/
    specify_dir = root / ".specify"
    if not specify_dir.is_dir():
        specify_dir = root / ".speckit"
    if not specify_dir.is_dir():
        return {"tool": "speckit", "confidence": "none", "directory": ""}

    has_spec = (specify_dir / "specification.md").is_file()
    if not has_spec:
        return {"tool": "speckit", "confidence": "none", "directory": str(specify_dir)}

    optional_files = [
        (specify_dir / "constitution.md").is_file(),
        (specify_dir / "technical-plan.md").is_file(),
        (specify_dir / "tasks.md").is_file(),
    ]
    optional_count = sum(optional_files)

    if optional_count >= 2:
        confidence = "high"
    else:
        confidence = "low"

    return {
        "tool": "speckit",
        "confidence": confidence,
        "directory": str(specify_dir),
    }


def _project_slug(root: Path, spec_title: str | None = None) -> str:
    """Derive project slug from specification title or directory name."""
    if spec_title:
        slug = re.sub(r"[^a-z0-9]+", "-", spec_title.lower()).strip("-")
        if slug:
            return slug
    return root.name.lower().replace(" ", "-")


def _locate_specify_dir(root: Path) -> Path | None:
    """Find the .specify/ or .speckit/ directory under root."""
    specify_dir = root / ".specify"
    if specify_dir.is_dir():
        return specify_dir
    speckit_dir = root / ".speckit"
    if speckit_dir.is_dir():
        return speckit_dir
    return None


def _infer_status_from_tasks(
    task_nodes: list[TaskNode],
) -> tuple[str, ParseWarning]:
    """Infer feature status from task completion ratio.

    Returns:
        (status_string, speckit.status_inferred warning)
    """
    if not task_nodes:
        status = "draft"
    else:
        done_count = sum(1 for t in task_nodes if t.status == "done")
        ratio = done_count / len(task_nodes)
        if ratio == 0.0:
            status = "draft"
        elif ratio < 1.0:
            status = "in_progress"
        else:
            status = "done"

    warning = ParseWarning(
        code="speckit.status_inferred",
        field="status",
        severity="info",
        message=f"Status '{status}' inferred from task completion ratio",
        source_excerpt=None,
    )
    return status, warning


def parse_speckit_project(
    root: Path,
    registry_path: Optional[Path] = None,
) -> list:
    """Parse a full SpecKit .specify/ directory into an IR node tree.

    Args:
        root: Project root directory containing .specify/ or .speckit/
        registry_path: Path to registry JSON. Defaults to
            specify_dir/.ironspec-registry.json.

    Returns:
        Flat list: [raw_import, constitution_node (if any),
                    *phase_nodes, *task_nodes, spec_node].
        Returns [] if no .specify/ or .speckit/ directory found.
    """
    specify_dir = _locate_specify_dir(root)
    if specify_dir is None:
        return []

    if registry_path is None:
        registry_path = specify_dir / ".ironspec-registry.json"

    registry = Registry.load(registry_path)
    nodes: list = []

    # -----------------------------------------------------------------------
    # Discover present files and compute checksums
    # -----------------------------------------------------------------------
    spec_path = specify_dir / "specification.md"
    constitution_path = specify_dir / "constitution.md"
    tech_plan_path = specify_dir / "technical-plan.md"
    tasks_path = specify_dir / "tasks.md"

    present_files: dict[str, Path] = {}
    for name, p in [
        ("specification.md", spec_path),
        ("constitution.md", constitution_path),
        ("technical-plan.md", tech_plan_path),
        ("tasks.md", tasks_path),
    ]:
        if p.is_file():
            present_files[name] = p

    if not present_files:
        return []

    checksums = {name: file_checksum(p) for name, p in present_files.items()}
    source_files = [str(p.relative_to(root)) for p in present_files.values()]
    date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    # -----------------------------------------------------------------------
    # Determine project slug (from specification.md frontmatter or first h1)
    # -----------------------------------------------------------------------
    project_slug = _project_slug(root)
    spec_title: str | None = None
    spec_fm: dict = {}
    spec_body: str = ""

    if spec_path.is_file():
        spec_fm, spec_body = read_frontmatter(spec_path)
        spec_title = spec_fm.get("title", "")
        if not spec_title:
            h1_match = re.search(r"^#\s+(.+)$", spec_body, re.MULTILINE)
            spec_title = h1_match.group(1).strip() if h1_match else None
        project_slug = _project_slug(root, spec_title)

    # -----------------------------------------------------------------------
    # Build one raw import ContextNode for the whole .specify/ project (D-16)
    # -----------------------------------------------------------------------
    raw_import = ContextNode(
        id=f"raw-speckit-{project_slug}-{date_str}",
        title=f"Raw Import: {specify_dir.name}",
        version=date_str,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="context",
        status="done",
        source_tool="native",
        source_file=str(specify_dir.relative_to(root)),
        imported_at=datetime.now(timezone.utc),
        derived_from=None,
        extensions={
            "tool": "speckit",
            "data": {
                "raw_import": True,
                "checksums": checksums,
                "source_files": source_files,
            },
        },
    )
    nodes.append(raw_import)
    raw_import_id = raw_import.id

    # -----------------------------------------------------------------------
    # Parse constitution.md -> ConstitutionNode
    # -----------------------------------------------------------------------
    constitution_node: ConstitutionNode | None = None
    if constitution_path.is_file():
        constitution_node = parse_constitution(
            constitution_path, project_slug, raw_import_id, root
        )
        nodes.append(constitution_node)
        registry.update(
            str(constitution_path.relative_to(root)),
            constitution_node.id,
            checksums["constitution.md"],
        )

    # -----------------------------------------------------------------------
    # Parse specification.md -> PhaseNodes (one per feature)
    # -----------------------------------------------------------------------
    phase_nodes: list[PhaseNode] = []
    all_warnings: list[ParseWarning] = []

    if spec_path.is_file():
        features = extract_features(spec_body)
        constraints_list: list[str] = []

        # Parse constraints from technical-plan.md now so we can apply to PhaseNodes
        if tech_plan_path.is_file():
            constraints_list = extract_constraints(tech_plan_path)
            registry.update(
                str(tech_plan_path.relative_to(root)),
                raw_import_id,
                checksums["technical-plan.md"],
            )

        for feature in features:
            feature_num = feature["number"]
            feature_title = feature["title"]
            feature_body = feature["body"]
            is_heuristic = feature.get("heuristic", False)

            phase_id = f"speckit-{project_slug}-feature-{feature_num}"

            # Extract goal: first paragraph of feature body
            paragraphs = [p.strip() for p in feature_body.split("\n\n") if p.strip()]
            goal = paragraphs[0] if paragraphs else feature_title

            # Extract context: preamble text before the first ### subsection.
            # Storing only the pre-subsection preamble ensures that when the
            # emitter conditionally emits ### Background, re-parsing produces
            # the same context value (round-trip stable).
            context = extract_preamble(feature_body)

            ac = extract_acceptance_criteria(feature_body)
            in_scope = extract_scope(feature_body, "In Scope")
            out_of_scope = extract_scope(feature_body, "Out of Scope")

            governed_by = [constitution_node.id] if constitution_node else []

            phase_warnings: list[ParseWarning] = []
            if is_heuristic:
                phase_warnings.append(
                    ParseWarning(
                        code="speckit.feature_boundary_heuristic",
                        field="title",
                        severity="info",
                        message=(
                            f"Feature '{feature_title}' detected by heuristic "
                            "(no numbered ## Feature N heading found)"
                        ),
                        source_excerpt=None,
                    )
                )

            phase_node = PhaseNode(
                id=phase_id,
                title=feature_title,
                schema_version=CURRENT_SCHEMA_VERSION,
                type="phase",
                status="draft",  # Overridden after task correlation
                goal=goal,
                context=context,
                source_tool="speckit",
                source_file=str(spec_path.relative_to(root)),
                imported_at=datetime.now(timezone.utc),
                derived_from=raw_import_id,
                governed_by=governed_by,
                constraints=constraints_list,
                acceptance_criteria=ac,
                in_scope=in_scope,
                out_of_scope=out_of_scope,
                parse_warnings=[w.model_dump() for w in phase_warnings],
            )
            phase_nodes.append(phase_node)
            all_warnings.extend(phase_warnings)

        registry.update(
            str(spec_path.relative_to(root)),
            f"speckit-{project_slug}-spec",
            checksums["specification.md"],
        )

    # -----------------------------------------------------------------------
    # Parse tasks.md -> TaskNodes + correlation
    # -----------------------------------------------------------------------
    task_nodes: list[TaskNode] = []
    orphan_tasks: list[TaskNode] = []
    feature_map: dict[str, str] = {
        pn.id.split("feature-")[-1]: pn.id for pn in phase_nodes
    }

    if tasks_path.is_file():
        task_nodes = parse_tasks(tasks_path, project_slug, raw_import_id, root)
        registry.update(
            str(tasks_path.relative_to(root)),
            raw_import_id,
            checksums["tasks.md"],
        )

        if task_nodes:
            matched, orphan_tasks = correlate_tasks(task_nodes, feature_map)

            # Update PhaseNode children with matched task IDs + infer status
            for phase_node in phase_nodes:
                feature_task_ids = matched.get(phase_node.id, [])
                phase_node.children = list(feature_task_ids)

                # Collect TaskNodes for this phase
                phase_task_nodes = [t for t in task_nodes if t.id in feature_task_ids]
                status, status_warning = _infer_status_from_tasks(phase_task_nodes)
                phase_node.status = status
                existing_warnings = list(phase_node.parse_warnings or [])
                existing_warnings.append(status_warning.model_dump())
                phase_node.parse_warnings = existing_warnings
        else:
            # No tasks at all -- emit status_inferred warning for each phase
            for phase_node in phase_nodes:
                _, status_warning = _infer_status_from_tasks([])
                existing_warnings = list(phase_node.parse_warnings or [])
                existing_warnings.append(status_warning.model_dump())
                phase_node.parse_warnings = existing_warnings
    else:
        # No tasks.md -- emit status_inferred for each phase
        for phase_node in phase_nodes:
            _, status_warning = _infer_status_from_tasks([])
            existing_warnings = list(phase_node.parse_warnings or [])
            existing_warnings.append(status_warning.model_dump())
            phase_node.parse_warnings = existing_warnings

    # Add nodes in order: phase_nodes, then task_nodes (matched + orphans)
    nodes.extend(phase_nodes)
    nodes.extend(task_nodes)

    # -----------------------------------------------------------------------
    # Build SpecNode
    # -----------------------------------------------------------------------
    spec_children = [pn.id for pn in phase_nodes]
    if constitution_node:
        spec_children.append(constitution_node.id)
    spec_children.extend(ot.id for ot in orphan_tasks)

    # Orphan tasks become children of the spec rather than any phase
    # (they were already added to task_nodes above)

    spec_ac = [
        AcceptanceCriterion(description="All features complete", verifiable=True)
    ]

    # Extract overview text: text between the h1 and the first ## Feature heading.
    # The emitter writes the h1 from spec_node.title and reconstructs Feature
    # sections from PhaseNodes, so context must only contain the intro paragraph(s)
    # that appear before any ## heading. Including feature headings would cause
    # double-feature-section output on re-emit (round-trip break).
    _h1_stripped = re.sub(r"^#\s+[^\n]+\n*", "", spec_body, count=1)
    _h2_match = re.search(r"^##\s+", _h1_stripped, re.MULTILINE)
    if _h2_match:
        _spec_overview = _h1_stripped[: _h2_match.start()].strip()
    else:
        _spec_overview = _h1_stripped.strip()

    spec_node = SpecNode(
        id=f"speckit-{project_slug}-spec",
        title=spec_title or root.name,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="spec",
        status="in_progress",
        goal=(spec_title or root.name),
        context=_spec_overview[:500] if _spec_overview else "",
        source_tool="speckit",
        source_file=str(spec_path.relative_to(root)) if spec_path.is_file() else "",
        imported_at=datetime.now(timezone.utc),
        derived_from=raw_import_id,
        children=spec_children,
        acceptance_criteria=spec_ac,
        extensions={
            "tool": "speckit",
            "data": {
                "feature_count": len(phase_nodes),
                "spec_title": spec_title or "",
            },
        },
    )
    nodes.append(spec_node)

    # -----------------------------------------------------------------------
    # D-03: Read provenance footers from parsed .md files and populate
    # supersedes/origin_id for cross-tool re-imports.
    # D-02: auto-deprecate original node when superseded.
    # T-05-08: only trigger for cross-tool footers (source_tool != "speckit").
    # -----------------------------------------------------------------------
    from ironspec.parsers._provenance import parse_provenance_footer
    node_index = {n.id: n for n in nodes if hasattr(n, "id")}
    for node in nodes:
        source_file = getattr(node, "source_file", None)
        if not source_file:
            continue
        file_path = root / source_file
        if not file_path.is_file():
            continue
        try:
            content = file_path.read_text(encoding="utf-8")
        except OSError:
            continue
        prov = parse_provenance_footer(content)
        if prov is None:
            continue
        # T-05-08: only trigger cross-tool supersedes when source_tool differs
        if prov["source_tool"] == "speckit":
            continue
        node.supersedes = prov["node_id"]
        node.origin_id = prov["node_id"]
        # D-02: auto-deprecate original node if found in current parse
        original = node_index.get(prov["node_id"])
        if original is not None:
            original.status = "deprecated"

    # -----------------------------------------------------------------------
    # Save registry and prune stale entries
    # -----------------------------------------------------------------------
    seen_paths: set[str] = {str(p.relative_to(root)) for p in present_files.values()}
    registry.prune(seen_paths)
    registry.save(registry_path)

    return nodes
