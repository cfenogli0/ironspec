"""GSD parser - walks .planning/ directory and produces IR node tree."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path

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


def parse_gsd_project(root: Path) -> list:
    """Parse a full GSD .planning/ directory into an IR node tree.

    Returns flat list of all nodes: SpecNode, PhaseNodes, PlanNodes,
    TaskNodes, ContextNodes, ResearchNodes, and raw import ContextNodes.
    """
    planning = root / ".planning"
    phases_dir = planning / "phases"
    roadmap_path = planning / "ROADMAP.md"

    project_slug = _project_slug(root)
    nodes = []
    all_warnings: list[ParseWarning] = []

    # Parse ROADMAP.md
    if roadmap_path.is_file():
        raw_import = create_raw_import(roadmap_path, project_slug, str(roadmap_path.relative_to(root)))
        nodes.append(raw_import)

        fm, body = read_frontmatter(roadmap_path)
        title = fm.get("title", "")
        if not title:
            # Extract title from first H1 heading
            h1_match = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
            title = h1_match.group(1).strip() if h1_match else root.name

        # Update project_slug from title
        project_slug = _project_slug(root, title)

        overview = extract_overview(body)
        milestones = extract_milestones(body)
        phase_entries = extract_phases_from_roadmap(body)

        context_parts = []
        if overview:
            context_parts.append(overview)
        if milestones:
            context_parts.append(f"Milestones:\n{milestones}")

        # Build acceptance criteria from phase goals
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

        spec_node = SpecNode(
            id=f"gsd-{project_slug}-spec",
            title=title,
            schema_version=CURRENT_SCHEMA_VERSION,
            type="spec",
            status="in_progress",
            goal=overview[:500] if overview else title,
            context="\n\n".join(context_parts),
            source_tool="gsd",
            source_file=str(roadmap_path.relative_to(root)),
            imported_at=datetime.now(timezone.utc),
            derived_from=raw_import.id,
            acceptance_criteria=criteria,
            extensions={
                "tool": "gsd",
                "data": {
                    "phase_count": len(phase_entries),
                    "roadmap_title": title,
                },
            },
        )
    else:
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
            raw = create_raw_import(f, project_slug, rel_path)
            nodes.append(raw)

            if node_type == "plan":
                # Store raw import ID for plan files; PlanNode construction
                # is handled by parse_plan_file (wired in plan 03-02)
                phase_children.append(raw.id)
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
                        "data": {
                            "source_type": source_type,
                            "phase_number": padded,
                        },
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
                        "data": {
                            "source_type": source_type,
                            "phase_number": padded,
                        },
                    },
                )
                nodes.append(cn)
                phase_children.append(cn.id)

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
            phase_goal = phase_entry.get("goal") or phase_entry.get("description", "")
            for c in phase_entry.get("success_criteria", []):
                if isinstance(c, str):
                    phase_sc.append(AcceptanceCriterion(description=c, verifiable=True))

        phase_node = PhaseNode(
            id=phase_id,
            title=phase_entry["title"] if phase_entry else phase_slug,
            schema_version=CURRENT_SCHEMA_VERSION,
            type="phase",
            status=phase_entry.get("status", "draft") if phase_entry else "draft",
            goal=phase_goal,
            source_tool="gsd",
            source_file=str(phase_dir.relative_to(root)),
            imported_at=datetime.now(timezone.utc),
            derived_from=raw_import.id if roadmap_path.is_file() else None,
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
        # Fix derived_from for phases without roadmap
        if not roadmap_path.is_file():
            phase_node = PhaseNode(
                **{
                    **phase_node.model_dump(),
                    "source_tool": "native",
                    "derived_from": None,
                }
            )

        nodes.append(phase_node)
        spec_children.append(phase_id)

    spec_node.children = spec_children
    nodes.append(spec_node)

    return nodes


def parse_gsd_phase(phase_dir: Path) -> list:
    """Parse a single GSD phase directory into IR nodes.

    Used for incremental re-parse. Does not create SpecNode.
    """
    # Determine project root (grandparent of phase dir: phases/ -> .planning/ -> root)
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
            phase_children.append(raw.id)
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
