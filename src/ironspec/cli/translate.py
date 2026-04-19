"""ironspec translate command -- full pipeline orchestration.

Chains detect -> parse -> validate -> vault write into a single invocation
with dry-run support, session reports, and crash-safe error handling.

Design decisions:
- D-03: new top-level translate command
- D-04: session report on success
- D-05: write-last pattern (all in-memory before any vault writes)
- D-06: --dry-run shows preview without vault writes
- D-08: IRONSPEC_VAULT_PATH env var fallback
- D-09: no machine identity in reports, timestamp + source_path + source_tool only
- D-02: error-severity warnings -> exit 1 + ERROR-SEVERITY marker on stdout
- A1: in-memory AnyIRNodeAdapter.validate_python replicates validate_document behavior
"""

from __future__ import annotations

import sys
import traceback
from pathlib import Path

import click


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _conf_num(c: object) -> int:
    """Map string confidence values to integers for comparison."""
    if c == "high":
        return 2
    if c == "low":
        return 1
    return 0


def _write_session_report(
    vault_path: Path,
    project: str,
    source: str,
    source_tool_name: str,
    result: object,
    report_id: str,
) -> Path:
    """Write a session report to the vault reports directory.

    Returns the report path.
    """
    from datetime import datetime, timezone

    from ironspec.io.frontmatter import write_frontmatter
    from ironspec.vault.writer import assert_vault_access

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    report_path = vault_path / "specs" / project / "reports" / f"{report_id}.md"

    files_written = getattr(result, "files_written", [])
    files_skipped = getattr(result, "files_skipped", [])
    stubs_created = getattr(result, "stubs_created", [])
    warnings = getattr(result, "warnings", [])

    metadata: dict = {
        "id": report_id,
        "type": "session-report",
        "generated_at": timestamp,
        "source_path": source,
        "source_tool": source_tool_name,
        "nodes_written": len(files_written),
        "nodes_skipped": len(files_skipped),
        "stubs_created": len(stubs_created),
        "warning_count": len(warnings),
    }

    lines = [f"\n# Session Report: {timestamp}\n"]
    lines.append(f"\n## Source\n\n- **Path:** {source}\n- **Tool:** {source_tool_name}\n")
    lines.append("\n## Nodes Created\n")
    if files_written:
        for f in files_written:
            lines.append(f"- {f}")
    else:
        lines.append("- (none)")
    lines.append("")

    if files_skipped:
        lines.append("\n## Nodes Skipped (unchanged)\n")
        for f in files_skipped:
            lines.append(f"- {f}")
        lines.append("")

    if stubs_created:
        lines.append("\n## Stubs Created\n")
        for s in stubs_created:
            lines.append(f"- {s}")
        lines.append("")

    if warnings:
        lines.append(f"\n## Warnings ({len(warnings)})\n")
        for w in warnings:
            severity = w.severity if hasattr(w, "severity") else w.get("severity", "info")
            message = w.message if hasattr(w, "message") else w.get("message", str(w))
            lines.append(f"- **{severity}**: {message}")
        lines.append("")

    lines.append("\n## Next Steps\n")
    lines.append("- [ ] Review translated IR nodes in vault")
    lines.append("- [ ] Verify acceptance criteria mapping is complete")
    lines.append("- [ ] Add any missing cross-node relationships")
    lines.append("")

    body = "\n".join(lines)
    assert_vault_access(report_path, vault_path)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    write_frontmatter(report_path, metadata, body)
    return report_path


def _write_crash_report(
    vault_path: Path,
    project: str,
    source: str,
    exc: BaseException,
) -> Path | None:
    """Write a crash report to the vault reports directory.

    Wrapped in its own try/except -- returns None if crash report itself fails.
    (Pitfall 4: crash report write failure must not mask original error.)
    """
    try:
        from datetime import datetime, timezone

        from ironspec.io.frontmatter import write_frontmatter
        from ironspec.vault.writer import assert_vault_access

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        report_id = f"crash-{timestamp}"
        report_path = vault_path / "specs" / project / "reports" / f"{report_id}.md"

        error_str = f"{type(exc).__name__}: {exc}"
        tb_str = traceback.format_exc()

        metadata: dict = {
            "id": report_id,
            "type": "crash-report",
            "generated_at": timestamp,
            "source_path": source,
            "error": error_str,
        }

        lines = [f"\n# Crash Report: {timestamp}\n"]
        lines.append(f"\n## Source\n\n{source}\n")
        lines.append(f"\n## Error\n\n```\n{error_str}\n```\n")
        lines.append(f"\n## Traceback\n\n```\n{tb_str}\n```\n")
        lines.append("\nNo vault writes were performed (write-last pattern).\n")

        body = "\n".join(lines)
        assert_vault_access(report_path, vault_path)
        report_path.parent.mkdir(parents=True, exist_ok=True)
        write_frontmatter(report_path, metadata, body)
        return report_path
    except Exception:
        return None


def _print_dry_run_preview(
    nodes: list,
    source_tool_name: str,
    vault_path: Path,
    project: str,
    source: str,
) -> None:
    """Print a dry-run preview of what would be written."""
    from ironspec.vault.writer import _route_node

    click.echo("DRY RUN -- no vault writes")
    click.echo(f"Source: {source}")
    click.echo(f"Tool: {source_tool_name}")
    click.echo(f"Nodes ({len(nodes)}):")
    for node in nodes:
        node_path = _route_node(node, vault_path, project)
        title = getattr(node, "title", "")
        click.echo(f"  {node.type}: {node.id} -- {title} -> {node_path}")

    # Collect all parse warnings across nodes
    all_warnings = []
    for node in nodes:
        pws = getattr(node, "parse_warnings", [])
        all_warnings.extend(pws)

    if all_warnings:
        info_count = sum(
            1 for w in all_warnings
            if (w.get("severity") if isinstance(w, dict) else w.severity) == "info"
        )
        warn_count = sum(
            1 for w in all_warnings
            if (w.get("severity") if isinstance(w, dict) else w.severity) == "warn"
        )
        err_count = sum(
            1 for w in all_warnings
            if (w.get("severity") if isinstance(w, dict) else w.severity) == "error"
        )
        click.echo(
            f"Warnings: {len(all_warnings)} (info: {info_count}, warn: {warn_count}, error: {err_count})"
        )
    else:
        click.echo("Warnings: none")


# ---------------------------------------------------------------------------
# Command
# ---------------------------------------------------------------------------


@click.command()
@click.argument("source", type=click.Path(exists=True))
@click.option(
    "--vault-path",
    envvar="IRONSPEC_VAULT_PATH",
    required=True,
    type=click.Path(),
    help="Path to vault root. Falls back to IRONSPEC_VAULT_PATH env var.",
)
@click.option("--project", required=True, help="Project slug for subdirectory routing.")
@click.option(
    "--from",
    "source_tool",
    type=click.Choice(["gsd", "speckit", "auto"]),
    default="auto",
    help="Source tool parser to use.",
)
@click.option(
    "--dry-run",
    is_flag=True,
    default=False,
    help="Parse and validate without vault writes.",
)
def translate(
    source: str,
    vault_path: str,
    project: str,
    source_tool: str,
    dry_run: bool,
) -> None:
    """Parse SOURCE and translate IR nodes to the vault."""
    root = Path(source)
    vp = Path(vault_path)

    try:
        # ------------------------------------------------------------------
        # Step 1: Detect source tool
        # ------------------------------------------------------------------
        if source_tool == "auto":
            from ironspec.parsers.gsd import detect_gsd
            from ironspec.parsers.speckit import detect_speckit

            gsd_result = detect_gsd(root)
            speckit_result = detect_speckit(root)
            gsd_n = _conf_num(gsd_result.get("confidence", 0))
            speckit_n = _conf_num(speckit_result.get("confidence", 0))

            if gsd_n == 0 and speckit_n == 0:
                click.echo(
                    "ERROR: Could not auto-detect source tool. Use --from to specify.",
                    err=True,
                )
                sys.exit(1)
            elif gsd_n >= speckit_n:
                source_tool = "gsd"
            else:
                source_tool = "speckit"

        source_tool_name = source_tool

        # ------------------------------------------------------------------
        # Step 2: Parse
        # ------------------------------------------------------------------
        if source_tool_name == "gsd":
            from ironspec.parsers.gsd import parse_gsd_project

            nodes = parse_gsd_project(root)
        else:
            from ironspec.parsers.speckit import parse_speckit_project

            nodes = parse_speckit_project(root)

        # ------------------------------------------------------------------
        # Step 3: In-memory Pydantic validation (A1)
        # Re-validates each node's model_dump() through AnyIRNodeAdapter to
        # catch constraint violations equivalent to validate_document().
        # ------------------------------------------------------------------
        from ironspec.models import AnyIRNodeAdapter

        validation_errors: list[str] = []
        for node in nodes:
            try:
                AnyIRNodeAdapter.validate_python(node.model_dump())
            except Exception as ve:
                if hasattr(ve, "errors"):
                    for err in ve.errors():
                        loc = " -> ".join(str(p) for p in err.get("loc", []))
                        msg = err.get("msg", str(err))
                        validation_errors.append(
                            f"{node.id}: {loc}: {msg}" if loc else f"{node.id}: {msg}"
                        )
                else:
                    validation_errors.append(f"{node.id}: {ve}")

        if validation_errors:
            for e in validation_errors:
                click.echo(f"VALIDATION ERROR: {e}", err=True)
            raise RuntimeError(
                f"{len(validation_errors)} node(s) failed in-memory validation"
            )

        # ------------------------------------------------------------------
        # Step 4: Check error-severity parse warnings (D-02)
        # ------------------------------------------------------------------
        all_parse_warnings = []
        for node in nodes:
            all_parse_warnings.extend(getattr(node, "parse_warnings", []))

        error_sev_warnings = [
            w for w in all_parse_warnings
            if (w.get("severity") if isinstance(w, dict) else w.severity) == "error"
        ]

        if error_sev_warnings:
            err_count = len(error_sev_warnings)
            # Print to stdout (not stderr) so the Claude Code skill can detect it
            click.echo(f"ERROR-SEVERITY: {err_count} error-severity warning(s) found")
            _write_crash_report(vp, project, source, RuntimeError(
                f"ERROR-SEVERITY: {err_count} error-severity parse warning(s)"
            ))
            sys.exit(1)

        # ------------------------------------------------------------------
        # Step 5: Dry-run branch (D-06)
        # ------------------------------------------------------------------
        if dry_run:
            _print_dry_run_preview(nodes, source_tool_name, vp, project, source)
            sys.exit(0)

        # ------------------------------------------------------------------
        # Step 6: Vault write (single write point per D-05)
        # ------------------------------------------------------------------
        from ironspec.vault import write_to_vault

        result = write_to_vault(nodes, vp, project)

        # ------------------------------------------------------------------
        # Step 7: Session report (D-04, SKLL-04)
        # ------------------------------------------------------------------
        from datetime import datetime, timezone

        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        session_report_id = f"session-{timestamp}"
        session_report_path = _write_session_report(
            vp, project, source, source_tool_name, result, session_report_id
        )

        # ------------------------------------------------------------------
        # Step 8: Terminal summary (D-04)
        # ------------------------------------------------------------------
        click.echo(f"Translated {source} ({source_tool_name})")
        click.echo(f"  Nodes written: {len(result.files_written)}")
        click.echo(f"  Nodes skipped: {len(result.files_skipped)}")
        click.echo(f"  Stubs created: {len(result.stubs_created)}")
        click.echo(f"  Warnings: {len(result.warnings)}")
        click.echo(f"  Session report: {session_report_path}")

        # ------------------------------------------------------------------
        # Step 9: Exit code
        # ------------------------------------------------------------------
        if result.warnings:
            sys.exit(2)
        sys.exit(0)

    except SystemExit:
        raise
    except Exception as exc:
        # Write crash report (write-last: no IR nodes were written at this point
        # if the error occurred before Step 6, or we accept partial vault state
        # is only possible if write_to_vault itself raised)
        crash_path = _write_crash_report(vp, project, source, exc)
        if crash_path is None:
            # Crash report write failed -- print original error to stderr
            click.echo(f"ERROR: {exc}", err=True)
        else:
            click.echo(f"ERROR: {exc}", err=True)
            click.echo(f"Crash report: {crash_path}", err=True)
        sys.exit(1)
