"""Parser-agnostic round-trip test harness (D-10).

Takes (parse_fn, emit_fn, source_dir) and returns a structured diff report.
Phase 4 reuses this for SpecKit round-trip testing.

Design: FieldDiff captures per-field differences between original and
round-tripped IR nodes. RoundTripReport aggregates diffs, separates
explained vs unexplained, and sets passed=True when all diffs are explained.
"""

from __future__ import annotations

import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


@dataclass
class FieldDiff:
    """A single field-level difference between original and round-tripped nodes."""

    node_id: str
    field: str
    original: Any
    round_tripped: Any
    explained_by: str | None = None


@dataclass
class RoundTripReport:
    """Result of a round-trip test: parse -> emit -> re-parse -> diff."""

    source_dir: str
    node_count_original: int
    node_count_round_tripped: int
    diffs: list[FieldDiff] = field(default_factory=list)
    unexplained_diffs: list[FieldDiff] = field(default_factory=list)
    passed: bool = False


# Metadata fields excluded from comparison (D-09, plan spec)
# source_file and derived_from are path-dependent and always differ
# in round-trip (D-08: semantic equivalence, not byte-exact paths)
SKIP_FIELDS = frozenset({
    "imported_at",
    "emit_targets",
    "last_validated",
    "parse_warnings",
    "emit_warnings",
    "version",
    "source_file",
    "derived_from",
    # extensions contain tool-specific data that is inherently
    # parser-run-dependent (raw content, checksums, paths)
    "extensions",
    # children contain generated node IDs that differ across parse runs
    "children",
    # supersedes references prior parse artifacts
    "supersedes",
})


# Regex to strip IronSpec provenance footers from content fields
_PROVENANCE_RE = re.compile(
    r"\n*---\n\*IronSpec Provenance:.*?\*\n*$",
    re.DOTALL,
)


def _strip_provenance(value: Any) -> Any:
    """Strip provenance footer and normalize whitespace for comparison.

    Emitter appends provenance footers (D-14/EMIT-04) and may alter
    trailing whitespace. Neither is semantically meaningful per D-08.
    """
    if isinstance(value, str):
        cleaned = _PROVENANCE_RE.sub("", value)
        return cleaned.strip()
    return value


def _normalize_criteria(value: Any) -> Any:
    """Normalize acceptance_criteria list for comparison.

    Strips whitespace from criterion descriptions so minor formatting
    differences (trailing spaces, newlines) do not produce false diffs.
    """
    if not isinstance(value, list):
        return value
    normalized = []
    for item in value:
        if hasattr(item, "description"):
            # AcceptanceCriterion object - compare by stripped description
            normalized.append(
                (item.description.strip() if item.description else "",
                 getattr(item, "verifiable", True))
            )
        else:
            normalized.append(item)
    return normalized


def _is_raw_import(node) -> bool:
    """Check if node is a raw-import ContextNode."""
    if getattr(node, "type", None) != "context":
        return False
    ext = getattr(node, "extensions", None)
    if ext is None:
        return False
    if isinstance(ext, dict):
        data = ext.get("data", {})
    elif hasattr(ext, "data"):
        data = ext.data
    else:
        return False
    return data.get("raw_import", False) is True


def _find_explaining_warning(
    original_node, rt_node, field_name: str
) -> str | None:
    """Check if a parse_warning or emit_warning explains a field diff.

    Searches:
    1. original_node.parse_warnings for warnings matching field_name
    2. original_node.emit_warnings
    3. rt_node.parse_warnings (re-parse may generate warnings about artifacts)
    """
    for node in (original_node, rt_node):
        for warning_list_name in ("parse_warnings", "emit_warnings"):
            warnings = getattr(node, warning_list_name, [])
            if not warnings:
                continue
            for w in warnings:
                w_field = w.get("field", "") if isinstance(w, dict) else getattr(w, "field", "")
                w_message = w.get("message", "") if isinstance(w, dict) else getattr(w, "message", "")
                w_code = w.get("code", "") if isinstance(w, dict) else getattr(w, "code", "")

                # Match if warning field matches or contains the differing field name
                if field_name in w_field or w_field in field_name:
                    return w_code or w_message
                # Also check if the field name appears in the warning message
                if field_name in w_message:
                    return w_code or w_message

    return None


def compare_nodes(
    original: list,
    round_tripped: list,
    emit_result_warnings: list | None = None,
) -> list[FieldDiff]:
    """Compare two sets of IR nodes field-by-field.

    Matches nodes by ID. Reports diffs on every non-metadata field.
    Metadata fields excluded: imported_at, emit_targets, last_validated,
    parse_warnings, emit_warnings, version.

    Args:
        emit_result_warnings: Optional list of EmitWarning from the EmitResult,
            used to explain diffs that are caused by emitter-level limitations.
    """
    diffs: list[FieldDiff] = []
    orig_by_id = {n.id: n for n in original}
    rt_by_id = {n.id: n for n in round_tripped}

    # Missing nodes (in original but not round-tripped)
    for nid in orig_by_id:
        if nid not in rt_by_id:
            diffs.append(FieldDiff(
                node_id=nid,
                field="(node)",
                original="exists",
                round_tripped="missing",
            ))

    # Extra nodes (in round-tripped but not original)
    for nid in rt_by_id:
        if nid not in orig_by_id:
            diffs.append(FieldDiff(
                node_id=nid,
                field="(node)",
                original="missing",
                round_tripped="exists",
            ))

    # Compare shared nodes field-by-field
    for nid in orig_by_id:
        if nid not in rt_by_id:
            continue
        orig = orig_by_id[nid]
        rt = rt_by_id[nid]

        # Get all model fields from the node class (not instance)
        if hasattr(type(orig), "model_fields"):
            field_names = type(orig).model_fields.keys()
        else:
            field_names = vars(orig).keys()

        for fname in field_names:
            if fname in SKIP_FIELDS:
                continue

            orig_val = getattr(orig, fname, None)
            rt_val = getattr(rt, fname, None)

            # Strip provenance footers from content fields before comparison
            # (emitter adds footers per D-14/EMIT-04 which are not part of IR data)
            if fname in ("content", "context", "goal", "description"):
                orig_val = _strip_provenance(orig_val)
                rt_val = _strip_provenance(rt_val)

            # Normalize acceptance_criteria for comparison (Bug 5 fix):
            # strip whitespace from descriptions to handle minor formatting diffs
            if fname == "acceptance_criteria":
                orig_val = _normalize_criteria(orig_val)
                rt_val = _normalize_criteria(rt_val)

            if orig_val != rt_val:
                explanation = _find_explaining_warning(orig, rt, fname)
                # Also check emit-result-level warnings
                if explanation is None and emit_result_warnings:
                    for ew in emit_result_warnings:
                        ew_field = ew.get("field", "") if isinstance(ew, dict) else getattr(ew, "field", "")
                        ew_code = ew.get("code", "") if isinstance(ew, dict) else getattr(ew, "code", "")
                        if fname in ew_field or ew_field in fname:
                            explanation = ew_code
                            break
                diffs.append(FieldDiff(
                    node_id=nid,
                    field=fname,
                    original=orig_val,
                    round_tripped=rt_val,
                    explained_by=explanation,
                ))

    return diffs


def round_trip_test(
    parse_fn: Callable,
    emit_fn: Callable,
    source_dir: Path,
    work_dir: Path | None = None,
) -> RoundTripReport:
    """Run a full round-trip test: parse -> emit -> re-parse -> diff.

    1. parse_fn(source_dir) -> original nodes
    2. emit_fn(original_nodes, work_dir, overwrite=True) -> emitted files
    3. parse_fn(work_dir) -> round-tripped nodes
    4. Filter raw import nodes from both lists
    5. Diff original vs round-tripped field-by-field
    6. Check every diff is explained by a parse_warning or emit_warning

    Args:
        parse_fn: Callable[[Path], list[AnyIRNode]] - parser function
        emit_fn: Callable[[list, Path, bool], EmitResult] - emitter function
        source_dir: Source directory to parse
        work_dir: Optional working directory for emitted output.
            If None, creates a temporary directory.

    Returns:
        RoundTripReport with diffs, unexplained_diffs, and passed flag.
    """
    # Use TemporaryDirectory context managers to ensure cleanup
    with tempfile.TemporaryDirectory(prefix="ironspec-rt-work-") as _work_tmp, \
         tempfile.TemporaryDirectory(prefix="ironspec-rt-reg1-") as _reg1_tmp, \
         tempfile.TemporaryDirectory(prefix="ironspec-rt-reg2-") as _reg2_tmp:

        if work_dir is None:
            work_dir = Path(_work_tmp)

        orig_registry = Path(_reg1_tmp) / "orig-registry.json"
        rt_registry = Path(_reg2_tmp) / "rt-registry.json"

        # Step 1: Parse original
        original_nodes = parse_fn(source_dir, registry_path=orig_registry)

        # Step 2: Emit to work_dir
        emit_result = emit_fn(original_nodes, work_dir, overwrite=True)

        # Collect emit-level warnings for explanation matching
        emit_warnings = []
        if emit_result and hasattr(emit_result, "warnings"):
            emit_warnings = emit_result.warnings or []

        # Step 3: Re-parse emitted output
        round_tripped_nodes = parse_fn(work_dir, registry_path=rt_registry)

        # Step 4: Filter raw imports from both lists
        filtered_original = [n for n in original_nodes if not _is_raw_import(n)]
        filtered_rt = [n for n in round_tripped_nodes if not _is_raw_import(n)]

        # Step 5: Compare nodes
        diffs = compare_nodes(filtered_original, filtered_rt, emit_warnings)

        # Step 6: Separate unexplained diffs
        unexplained = [d for d in diffs if d.explained_by is None]

        return RoundTripReport(
            source_dir=str(source_dir),
            node_count_original=len(filtered_original),
            node_count_round_tripped=len(filtered_rt),
            diffs=diffs,
            unexplained_diffs=unexplained,
            passed=len(unexplained) == 0,
        )
