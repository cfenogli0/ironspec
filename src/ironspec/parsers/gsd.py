"""GSD parser - walks .planning/ directory and produces IR node tree."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from ironspec.io.frontmatter import read_frontmatter
from ironspec.models import (
    CURRENT_SCHEMA_VERSION,
    AcceptanceCriterion,
    ContextNode,
    PhaseNode,
    ResearchNode,
    SpecNode,
)
from ironspec.models.warnings import ParseWarning
from ironspec.parsers._plan import parse_plan_file
from ironspec.parsers._registry import Registry, create_raw_import, file_checksum
from ironspec.parsers._roadmap import (
    _pad_phase_number,
    extract_milestones,
    extract_overview,
    extract_phases_from_roadmap,
)


def detect_gsd(root: Path) -> dict:
    """Check if root is a GSD project.

    Three-indicator heuristic (D-21):
    1. .planning/ROADMAP.md exists
    2. .planning/phases/ directory exists
    3. At least one PLAN.md under phases/

    Returns: {"tool": "gsd", "confidence": "high"|"low"|"none"}
    """
    planning = root / ".planning"

    has_roadmap = (planning / "ROADMAP.md").is_file()
    has_phases_dir = (planning / "phases").is_dir()
    has_plan = False

    if has_phases_dir:
        for f in (planning / "phases").rglob("*PLAN.md"):
            has_plan = True
            break

    if has_roadmap and has_phases_dir and has_plan:
        return {"tool": "gsd", "confidence": "high"}
    if has_roadmap or has_phases_dir:
        return {"tool": "gsd", "confidence": "low"}
    return {"tool": "gsd", "confidence": "none"}


def _project_slug(root: Path, roadmap_title: str | None = None) -> str:
    """Derive project slug from ROADMAP title or directory name."""
    if roadmap_title:
        slug = re.sub(r"[^a-z0-9]+", "-", roadmap_title.lower()).strip("-")
        if slug:
            return slug
    return root.name.lower().replace(" ", "-")


def _locate_phase_dirs(phases_dir: Path) -> list[tuple[str, str, Path]]:
    """Find phase directories and extract their number/slug.

    Returns list of (phase_number, slug, dir_path).
    """
    results = []
    if not phases_dir.is_dir():
        return results
    for d in sorted(phases_dir.iterdir()):
        if not d.is_dir():
            continue
        match = re.match(r"^(\d+(?:\.\d+)?)-(.+)$", d.name)
        if match:
            results.append((match.group(1), match.group(2), d))
    return results


def _classify_file(filename: str) -> tuple[str, str]:
    """Classify a phase file by name. Returns (node_type, source_type).

    node_type: 'context', 'research', 'plan', or 'skip'
    source_type: 'context', 'research', 'discussion_log', 'summary', etc.
    """
    upper = filename.upper()
    if "PLAN.md" in filename and "SUMMARY" not in upper:
        return "plan", "plan"
    if "RESEARCH" in upper:
        return "research", "research"
    if "CONTEXT" in upper:
        return "context", "context"
    if "DISCUSSION" in upper:
        return "context", "discussion_log"
    if "SUMMARY" in upper:
        return "context", "summary"
    if "VERIFICATION" in upper:
        return "context", "verification"
    if "VALIDATION" in upper:
        return "context", "validation"
    if "UAT" in upper:
        return "context", "uat"
    if filename.endswith(".md"):
        return "context", "other"
    return "skip", ""


_GOVERNANCE_KEYWORDS = re.compile(
    r"\b(constitution|principles|governed.by|governance)\b", re.IGNORECASE
)


def parse_gsd_project(
    root: Path,
    registry_path: Optional[Path] = None,
) -> list:
    """Parse a full GSD .planning/ directory into an IR node tree.

    Args:
        root: Project root directory containing .planning/
        registry_path: Path to the registry JSON file for supersedes detection.
            Defaults to root/.planning/.ironspec-registry.json.

    Returns flat list of all nodes: SpecNode, PhaseNodes, PlanNodes,
    TaskNodes, ContextNodes, ResearchNodes, and raw import ContextNodes.
    """
    planning = root / ".planning"
    phases_dir = planning / "phases"
    roadmap_path = planning / "ROADMAP.md"

    if registry_path is None:
        registry_path = planning / ".ironspec-registry.json"

    # Load registry for supersedes detection (D-16, D-17)
    registry = Registry.load(registry_path)

    project_slug = _project_slug(root)
    nodes = []
    all_warnings: list[ParseWarning] = []
    phase_entries = []
    seen_paths: set[str] = set()  # Track all file paths for registry pruning

    # Parse ROADMAP.md
    roadmap_raw_import = None
    if roadmap_path.is_file():
        rel_path = str(roadmap_path.relative_to(root))
        seen_paths.add(rel_path)
        current_checksum = file_checksum(roadmap_path)

        entry = registry.get(rel_path) if not registry.has_changed(rel_path, current_checksum) else None
        if entry and "node_id" in entry:
            # Unchanged and valid registry entry - reuse existing node IDs
            roadmap_raw_import_id = entry["node_id"]
        else:
            # Changed or new - create raw import
            raw_import = create_raw_import(roadmap_path, project_slug, rel_path)
            nodes.append(raw_import)
            roadmap_raw_import = raw_import
            roadmap_raw_import_id = raw_import.id

            # Check for supersedes
            prior = registry.get(rel_path)
            # Registry update
            registry.update(rel_path, raw_import.id, current_checksum)

        fm, body = read_frontmatter(roadmap_path)
        title = fm.get("title", "")
        if not title:
            h1_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
            title = h1_match.group(1).strip() if h1_match else root.name

        project_slug = _project_slug(root, title)

        overview = extract_overview(body)
        milestones = extract_milestones(body)
        phase_entries = extract_phases_from_roadmap(body)

        criteria = []
        for pe in phase_entries:
            sc = pe.get("success_criteria", [])
            for c in (sc if isinstance(sc, list) else []):
                criteria.append(
                    AcceptanceCriterion(description=c, verifiable=True)
                )
        if not criteria:
            criteria.append(
                AcceptanceCriterion(
                    description="All phases complete",
                    verifiable=True,
                )
            )

        # Store milestones in extensions.data rather than encoding
        # into context with an in-band "Milestones:" separator (WR-08).
        ext_data: dict = {
            "phase_count": len(phase_entries),
            "roadmap_title": title,
        }
        if milestones:
            ext_data["milestones"] = milestones

        spec_node = SpecNode(
            id=f"gsd-{project_slug}-spec",
            title=title,
            schema_version=CURRENT_SCHEMA_VERSION,
            type="spec",
            status="in_progress",
            goal=overview[:500] if overview else title,
            context=overview or "",
            source_tool="gsd",
            source_file=str(roadmap_path.relative_to(root)),
            imported_at=datetime.now(timezone.utc),
            derived_from=roadmap_raw_import_id,
            acceptance_criteria=criteria,
            extensions={
                "tool": "gsd",
                "data": ext_data,
            },
        )
    else:
        roadmap_raw_import_id = None
        spec_node = SpecNode(
            id=f"gsd-{project_slug}-spec",
            title=root.name,
            schema_version=CURRENT_SCHEMA_VERSION,
            type="spec",
            status="draft",
            goal=root.name,
            source_tool="native",
            acceptance_criteria=[
                AcceptanceCriterion(description="Project parsed", verifiable=True)
            ],
        )

    # Parse phase directories
    phase_dirs = _locate_phase_dirs(phases_dir)
    spec_children = []

    for phase_num, phase_slug, phase_dir in phase_dirs:
        padded = _pad_phase_number(phase_num)
        phase_entry = None
        if roadmap_path.is_file():
            for pe in phase_entries:
                if _pad_phase_number(pe["number"]) == padded:
                    phase_entry = pe
                    break

        phase_id = f"gsd-{project_slug}-phase-{padded}"
        phase_children = []
        phase_warnings = []

        # Walk phase directory files
        for f in sorted(phase_dir.iterdir()):
            if not f.is_file() or not f.name.endswith(".md"):
                continue

            node_type, source_type = _classify_file(f.name)
            if node_type == "skip":
                continue

            rel_path = str(f.relative_to(root))
            seen_paths.add(rel_path)
            current_checksum = file_checksum(f)

            # Supersedes check (D-16)
            if not registry.has_changed(rel_path, current_checksum):
                # Unchanged file - reuse existing node IDs, skip re-parse
                prior_entry = registry.get(rel_path)
                if prior_entry and "node_id" in prior_entry:
                    phase_children.append(prior_entry["node_id"])
                    continue
                # Registry corrupt - fall through to re-parse

            # Changed or new file - create raw import
            raw = create_raw_import(f, project_slug, rel_path)
            nodes.append(raw)

            # Check for prior entry (for supersedes link)
            prior_entry = registry.get(rel_path)
            prior_node_id = prior_entry.get("node_id") if prior_entry else None

            if node_type == "plan":
                # Parse PLAN.md into PlanNode + TaskNodes
                plan_node, task_nodes, plan_warnings = parse_plan_file(
                    f, project_slug, padded, raw.id
                )

                # Set supersedes on new plan node if prior entry exists
                if prior_node_id:
                    plan_node.supersedes = prior_node_id

                nodes.append(plan_node)
                nodes.extend(task_nodes)
                phase_children.append(plan_node.id)
                all_warnings.extend(plan_warnings)

                # Update registry with plan node ID
                registry.update(rel_path, plan_node.id, current_checksum)
                continue

            fm, body = read_frontmatter(f)

            if node_type == "research":
                node_id = f"gsd-{project_slug}-research-{padded}-{f.stem}"
                rn = ResearchNode(
                    id=node_id,
                    title=fm.get("title", f"Research: {f.stem}"),
                    schema_version=CURRENT_SCHEMA_VERSION,
                    type="research",
                    status="done",
                    source_tool="gsd",
                    source_file=rel_path,
                    imported_at=datetime.now(timezone.utc),
                    derived_from=raw.id,
                    supersedes=prior_node_id,
                    content=body,
                    domain=fm.get("domain", ""),
                    extensions={
                        "tool": "gsd",
                        "data": {
                            "source_type": source_type,
                            "phase_number": padded,
                        },
                    },
                )
                nodes.append(rn)
                phase_children.append(rn.id)
                registry.update(rel_path, node_id, current_checksum)

            elif node_type == "context":
                node_id = f"gsd-{project_slug}-context-{padded}-{f.stem}"
                cn = ContextNode(
                    id=node_id,
                    title=fm.get("title", f"Context: {f.stem}"),
                    schema_version=CURRENT_SCHEMA_VERSION,
                    type="context",
                    status="done",
                    source_tool="gsd",
                    source_file=rel_path,
                    imported_at=datetime.now(timezone.utc),
                    derived_from=raw.id,
                    supersedes=prior_node_id,
                    content=body,
                    extensions={
                        "tool": "gsd",
                        "data": {
                            "source_type": source_type,
                            "phase_number": padded,
                        },
                    },
                )
                nodes.append(cn)
                phase_children.append(cn.id)
                registry.update(rel_path, node_id, current_checksum)

                # Check for governance keywords (PARS-08)
                if _GOVERNANCE_KEYWORDS.search(body):
                    phase_warnings.append(
                        ParseWarning(
                            code="gsd.governance_keywords_detected",
                            field="content",
                            severity="info",
                            message=(
                                f"Governance keywords detected in {f.name}. "
                                "GSD parser does not fabricate ConstitutionNodes."
                            ),
                            source_excerpt=None,
                        )
                    )

        phase_goal = ""
        phase_sc: list[AcceptanceCriterion] = []
        if phase_entry:
            goal_candidate = phase_entry.get("goal") or phase_entry.get("description", "")
            # Don't use description as goal if it looks like a markdown heading
            # (regex bleed from list pattern capturing next section)
            if goal_candidate and not goal_candidate.startswith("#"):
                phase_goal = goal_candidate
            for c in phase_entry.get("success_criteria", []):
                if isinstance(c, str):
                    phase_sc.append(AcceptanceCriterion(description=c, verifiable=True))

        derived_from = roadmap_raw_import_id if roadmap_path.is_file() else None
        source_tool = "gsd" if derived_from else "native"

        phase_node = PhaseNode(
            id=phase_id,
            title=phase_entry["title"] if phase_entry else phase_slug,
            schema_version=CURRENT_SCHEMA_VERSION,
            type="phase",
            status=phase_entry.get("status", "draft") if phase_entry else "draft",
            goal=phase_goal,
            source_tool=source_tool,
            source_file=str(phase_dir.relative_to(root)),
            imported_at=datetime.now(timezone.utc),
            derived_from=derived_from,
            children=phase_children,
            acceptance_criteria=phase_sc,
            extensions={
                "tool": "gsd",
                "data": {
                    "phase_number": padded,
                    "phase_slug": phase_slug,
                },
            },
            parse_warnings=[w.model_dump() for w in phase_warnings],
        )

        nodes.append(phase_node)
        spec_children.append(phase_id)

    spec_node.children = spec_children

    # D-06/D-07/D-08: parse convention files if present
    from ironspec.parsers._conventions import discover_convention_files, parse_convention_files
    convention_files = discover_convention_files(root)
    if convention_files:
        const_node, conv_warnings = parse_convention_files(
            convention_files, project_slug, root, registry
        )
        if const_node:
            nodes.append(const_node)
            spec_node.governed_by = [const_node.id]
            spec_children.append(const_node.id)
        all_warnings.extend(conv_warnings)

    nodes.append(spec_node)

    # D-03: Read provenance footers from all parsed .md files and populate
    # supersedes/origin_id for cross-tool re-imports. D-02: auto-deprecate
    # original node when a re-importing node supersedes it.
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
        if prov["source_tool"] == "gsd":
            continue
        node.supersedes = prov["node_id"]
        node.origin_id = prov["node_id"]
        # D-02: auto-deprecate original node if found in current parse
        original = node_index.get(prov["node_id"])
        if original is not None:
            original.status = "deprecated"

    # Prune stale entries for deleted/renamed files
    registry.prune(seen_paths)

    # Save registry after parse
    registry.save(registry_path)

    return nodes


def parse_gsd_phase(phase_dir: Path, root: Path | None = None) -> list:
    """Parse a single GSD phase directory into IR nodes.

    Used for incremental re-parse. Does not create SpecNode.

    Args:
        phase_dir: Path to the phase directory.
        root: Project root directory. If None, assumes standard
            ``<root>/.planning/phases/<phase>/`` nesting (3 levels up).
    """
    if root is None:
        root = phase_dir.parent.parent.parent
    project_slug = _project_slug(root)

    match = re.match(r"^(\d+(?:\.\d+)?)-(.+)$", phase_dir.name)
    if not match:
        return []

    phase_num = match.group(1)
    padded = _pad_phase_number(phase_num)
    synthetic_derived = f"synthetic-{project_slug}-phase-{padded}"

    nodes = []
    phase_children = []

    for f in sorted(phase_dir.iterdir()):
        if not f.is_file() or not f.name.endswith(".md"):
            continue

        node_type, source_type = _classify_file(f.name)
        if node_type == "skip":
            continue

        rel_path = str(f.relative_to(root))
        raw = create_raw_import(f, project_slug, rel_path)
        nodes.append(raw)

        if node_type == "plan":
            # Parse PLAN.md into PlanNode + TaskNodes
            plan_node, task_nodes, _ = parse_plan_file(
                f, project_slug, padded, raw.id
            )
            nodes.append(plan_node)
            nodes.extend(task_nodes)
            phase_children.append(plan_node.id)
            continue

        fm, body = read_frontmatter(f)

        if node_type == "research":
            rn = ResearchNode(
                id=f"gsd-{project_slug}-research-{padded}-{f.stem}",
                title=fm.get("title", f"Research: {f.stem}"),
                schema_version=CURRENT_SCHEMA_VERSION,
                type="research",
                status="done",
                source_tool="gsd",
                source_file=rel_path,
                imported_at=datetime.now(timezone.utc),
                derived_from=raw.id,
                content=body,
                domain=fm.get("domain", ""),
                extensions={
                    "tool": "gsd",
                    "data": {"source_type": source_type, "phase_number": padded},
                },
            )
            nodes.append(rn)
            phase_children.append(rn.id)
        elif node_type == "context":
            cn = ContextNode(
                id=f"gsd-{project_slug}-context-{padded}-{f.stem}",
                title=fm.get("title", f"Context: {f.stem}"),
                schema_version=CURRENT_SCHEMA_VERSION,
                type="context",
                status="done",
                source_tool="gsd",
                source_file=rel_path,
                imported_at=datetime.now(timezone.utc),
                derived_from=raw.id,
                content=body,
                extensions={
                    "tool": "gsd",
                    "data": {"source_type": source_type, "phase_number": padded},
                },
            )
            nodes.append(cn)
            phase_children.append(cn.id)

    phase_node = PhaseNode(
        id=f"gsd-{project_slug}-phase-{padded}",
        title=phase_dir.name,
        schema_version=CURRENT_SCHEMA_VERSION,
        type="phase",
        status="draft",
        source_tool="gsd",
        source_file=str(phase_dir.relative_to(root)),
        imported_at=datetime.now(timezone.utc),
        derived_from=synthetic_derived,
        children=phase_children,
        extensions={
            "tool": "gsd",
            "data": {"phase_number": padded, "phase_slug": phase_dir.name},
        },
    )
    nodes.append(phase_node)
    return nodes
