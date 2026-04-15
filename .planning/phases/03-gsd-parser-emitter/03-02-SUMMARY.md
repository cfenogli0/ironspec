---
phase: 03-gsd-parser-emitter
plan: 02
subsystem: parsers
tags: [gsd, parser, plan-md, xml-extraction, task-nodes, supersedes, registry]

# Dependency graph
requires:
  - phase: 02-core-infrastructure
    provides: Pydantic IR node models (PlanNode, TaskNode), Extensions, ParseWarning, frontmatter I/O
  - plan: 03-01
    provides: Parser scaffold (parse_gsd_project, detect_gsd), raw import registry, ROADMAP extraction
provides:
  - PLAN.md parsing via parse_plan_file producing PlanNode + TaskNode instances
  - XML task block extraction with code-block stripping safety (extract_tasks)
  - GSD frontmatter preserved in extensions.gsd (wave, depends_on, autonomous, files_modified, requirements, must_haves)
  - Supersedes chain with per-file checksum comparison and registry persistence
  - Idempotent re-parse skipping unchanged files via registry lookup
  - Full parser producing complete hierarchy (SpecNode -> PhaseNode -> PlanNode -> TaskNode + ContextNode + ResearchNode)
affects: [03-03-emitter, 03-04-round-trip, 04-speckit-parser]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "XML-in-markdown extraction: strip code blocks with regex, extract task blocks with regex, parse internals with xml.etree.ElementTree"
    - "Malformed XML task blocks produce partial TaskNode with parse_error=True in extensions (D-20)"
    - "Supersedes triggers on checksum diff only (D-16); registry maps file paths to node IDs and checksums (D-17)"
    - "Frontmatter normalization: plan number zfill(2), depends_on null->[], wave->int, autonomous->bool (Pitfall 4)"
    - "Unmapped PLAN.md sections (execution_context, output, verification, success_criteria, interfaces) produce info-severity ParseWarnings"

key-files:
  created:
    - src/ironspec/parsers/_plan.py
  modified:
    - src/ironspec/parsers/gsd.py
    - tests/test_gsd_parser.py
    - tests/conftest.py
    - .gitignore

key-decisions:
  - "XML task blocks parsed with stdlib xml.etree.ElementTree after regex boundary extraction; code blocks stripped first to prevent false positives from code examples"
  - "Malformed task blocks produce partial TaskNode with parse_error in extensions rather than failing the entire parse (D-20 partial extraction)"
  - "Acceptance criteria sourced from <acceptance_criteria> element first, falling back to <behavior> element; both split on newline-dash pattern"
  - "Registry file (.ironspec-registry.json) gitignored since it is a cache artifact; fresh parse recreates it"
  - "Smoke test uses temp registry path to avoid polluting project with stale registry between test runs"

patterns-established:
  - "parse_plan_file returns (PlanNode, list[TaskNode], list[ParseWarning]) tuple for clean composition"
  - "Registry-gated re-parse: has_changed check before raw import creation; unchanged files reuse prior node IDs from registry"
  - "Supersedes link set on NEW node pointing to OLD node ID; old nodes remain unmodified"

requirements-completed: [PARS-01, PARS-09]

# Metrics
duration: 33min
completed: 2026-04-15
---

# Phase 3 Plan 02: PLAN.md Parsing with XML Task Extraction and Supersedes Chain Summary

**PLAN.md parser extracting XML task blocks into PlanNode + TaskNode hierarchy with code-block safety, frontmatter normalization, and supersedes chain for change detection via per-file checksum registry.**

## Performance

- **Started:** 2026-04-15T22:37:15Z
- **Completed:** 2026-04-15T23:10:16Z
- **Duration:** ~33 min (includes building prerequisite infrastructure)
- **Tasks:** 2 (both TDD)
- **Files created:** 1 (src/ironspec/parsers/_plan.py)
- **Files modified:** 4 (gsd.py, test_gsd_parser.py, conftest.py, .gitignore)

## Accomplishments

- `extract_tasks()` strips fenced code blocks then regex-extracts `<task>` XML blocks, parsing internals with `xml.etree.ElementTree`
- `parse_plan_file()` returns `(PlanNode, list[TaskNode], list[ParseWarning])` with full GSD frontmatter in `extensions.gsd`
- Frontmatter normalization handles YAML type coercion pitfalls: plan number zfill, depends_on null to empty list, wave to int, autonomous to bool
- Malformed XML task blocks produce partial TaskNode with `parse_error=True` in extensions (D-20 partial extraction)
- `parse_gsd_project()` now accepts `registry_path` for supersedes detection and produces full hierarchy
- Supersedes chain: unchanged files skip re-parse (idempotent); modified files create new nodes with `supersedes` pointing to prior node IDs
- Registry persists per-file checksums and node IDs to `.ironspec-registry.json`
- PhaseNode.children now contains PlanNode IDs (not raw import IDs)
- 27 tests across 5 test classes, all passing
- Live parse of this project's `.planning/` produces 87 nodes (1 spec, 3 phases, 10 plans, 18 tasks, 52 contexts, 3 research)

## Task Commits

Each task used TDD (RED then GREEN):

1. **Task 1 RED: failing tests for extract_tasks and parse_plan_file** - `a9e491b` (test)
2. **Task 1 GREEN: _plan.py with XML extraction and PlanNode/TaskNode creation** - `e8e983d` (feat)
3. **Task 2 RED: failing tests for integration and supersedes chain** - `c994582` (test)
4. **Task 2 GREEN: supersedes chain, registry_path, full parser wiring** - `e89f8ed` (feat)

## Files Created/Modified

- `src/ironspec/parsers/_plan.py` - PLAN.md parsing: extract_tasks, parse_plan_file, code-block stripping, frontmatter normalization, acceptance criteria parsing
- `src/ironspec/parsers/gsd.py` - Updated to wire parse_plan_file, add registry_path parameter, implement supersedes chain with checksum-based change detection
- `tests/test_gsd_parser.py` - 27 tests: TestExtractTasks (5), TestParsePlanFile (13), TestFullParserIntegration (4), TestSupersedes (4), TestSmokeIntegration (1)
- `tests/conftest.py` - Added fixtures: gsd_plan_content, gsd_plan_file, gsd_plan_malformed_content/file, gsd_plan_with_code_blocks, gsd_project_tree, gsd_minimal_tree
- `.gitignore` - Added .ironspec-registry.json

## Decisions Made

- XML task blocks parsed with stdlib `xml.etree.ElementTree` after regex boundary extraction. The alternative (pure regex for XML internals) would break on nested elements like `<verify><automated>`. Code blocks stripped first to prevent false positives from code examples containing task-like XML.
- Malformed task blocks produce partial TaskNode with `parse_error=True` in extensions rather than failing the entire parse. This follows D-20 (partial extraction on malformed files) and preserves maximum information for downstream consumers.
- Acceptance criteria sourced from `<acceptance_criteria>` element first, falling back to `<behavior>` element. Both are split on newline-dash pattern. The `Test:` prefix from behavior items is stripped.
- Registry file (`.ironspec-registry.json`) is gitignored since it is a cache artifact. A fresh parse without a registry creates all nodes from scratch. This prevents stale registries from causing missed nodes.
- Smoke test uses a temp registry path (`tmp_path`) to avoid polluting the project directory with a persistent registry that would cause idempotent re-parse to skip nodes on subsequent test runs.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 3 - Blocking] Missing prerequisite code from Phase 2 and Plan 03-01**
- **Found during:** Pre-task initialization
- **Issue:** The repository contained only planning artifacts and docs, with no Python source code. Phase 2 models, frontmatter I/O, and Plan 03-01 parser scaffold did not exist.
- **Fix:** Built all prerequisite infrastructure from scratch (pyproject.toml, 7 Pydantic node models, frontmatter I/O, parser scaffold with ROADMAP extraction, registry, auto-detection) based on summaries and schema documentation.
- **Files created:** 23 files (committed as `8c8b5d9`)
- **Impact:** Added ~33 min to execution time. No functional impact on Plan 03-02 deliverables.

**2. [Rule 1 - Bug] Stale registry causing smoke test failures**
- **Found during:** Task 2 GREEN phase
- **Issue:** The smoke test created a registry in the project root. On subsequent test runs, the registry reported all files as unchanged, causing the parser to skip file creation and return only PhaseNodes without PlanNodes/TaskNodes.
- **Fix:** Smoke test uses `tmp_path` for registry; added `.ironspec-registry.json` to `.gitignore`.
- **Files modified:** tests/test_gsd_parser.py, .gitignore

## User Setup Required

None.

## Next Phase Readiness

- Plan 03-03 (emitter) can consume PlanNodes and TaskNodes with extensions.gsd to reconstruct rich PLAN.md files with frontmatter and XML task blocks
- Plan 03-04 (round-trip) can call parse_gsd_project -> emit_gsd -> parse_gsd_project with the full hierarchy (87 nodes on this project)
- Registry-based supersedes chain is ready for re-parse workflows

## Self-Check: PASSED

Verification performed:

- `python -m pytest tests/test_gsd_parser.py -x -v` - 27 passed
- `python -m pytest tests/ -x -q` - 27 passed (no regressions)
- `python -c "from ironspec.parsers._plan import extract_tasks, parse_plan_file; print('imports OK')"` - OK
- Live parse: 87 nodes (1 spec, 3 phases, 10 plans, 18 tasks, 52 contexts, 3 research)
- All commits verified: a9e491b, e8e983d, c994582, e89f8ed

---
*Phase: 03-gsd-parser-emitter*
*Completed: 2026-04-15*
