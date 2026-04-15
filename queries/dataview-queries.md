# IronSpec — Dataview Query Library

Requires: Dataview plugin 0.5.x+
Vault path assumption: specs stored under `specs/` folder.
Adjust `FROM "specs/"` to match your vault structure.

---

## 1. SPEC STATUS DASHBOARD

All specs by status — the daily driver.

```dataview
TABLE
  goal AS "Goal",
  status AS "Status",
  source_tool AS "Tool",
  length(acceptance_criteria) AS "Criteria",
  length(parse_warnings) AS "Warnings"
FROM "specs/"
WHERE type = "spec"
SORT status ASC, title ASC
```

---

## 2. READY TO IMPLEMENT

Specs that are ready and have no unresolved blockers.
These should be in someone's hands.

```dataview
TABLE
  goal AS "Goal",
  depends_on AS "Depends On",
  source_tool AS "Tool"
FROM "specs/"
WHERE type = "spec"
AND status = "ready"
SORT title ASC
```

---

## 3. BLOCKED SPECS

What's stuck and why.

```dataview
TABLE
  title AS "Spec",
  blocked_by AS "Blocked By",
  source_tool AS "Tool",
  author AS "Author"
FROM "specs/"
WHERE type = "spec"
AND status = "blocked"
SORT title ASC
```

---

## 4. STALE IR NODES

IR nodes whose raw import source has been modified since last parse.
These need re-parsing. Drift detection in action.

```dataview
TABLE
  derived_from AS "Raw Source",
  imported_at AS "Imported",
  last_validated AS "Last Validated",
  source_tool AS "Tool"
FROM "specs/"
WHERE type = "spec"
AND derived_from != ""
AND last_validated < date(today) - dur(7 days)
SORT imported_at ASC
```

---

## 5. UNRESOLVED ERROR WARNINGS

Specs with error-severity parse warnings.
These are not safe to use until resolved.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "Tool",
  parse_warnings.field AS "Field",
  parse_warnings.message AS "Error"
FROM "specs/"
WHERE type = "spec"
FLATTEN parse_warnings
WHERE parse_warnings.severity = "error"
SORT title ASC
```

---

## 6. UNRESOLVED WARN WARNINGS

Lower urgency but should be reviewed before emitting.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "Tool",
  parse_warnings.field AS "Field",
  parse_warnings.message AS "Warning"
FROM "specs/"
WHERE type = "spec"
FLATTEN parse_warnings
WHERE parse_warnings.severity = "warn"
SORT title ASC
```

---

## 7. WARNING FREQUENCY BY FIELD

Which IR fields are most commonly losing data.
Use this to decide if a field needs schema promotion.

```dataview
TABLE rows.file.link AS "Specs Affected", length(rows) AS "Count"
FROM "specs/"
WHERE type = "spec"
FLATTEN parse_warnings
WHERE parse_warnings.severity != "info"
GROUP BY parse_warnings.field
SORT length(rows) DESC
```

---

## 8. WARNING FREQUENCY BY SOURCE TOOL

Which tools produce the most lossy imports.

```dataview
TABLE rows.file.link AS "Affected Specs", length(rows) AS "Warning Count"
FROM "specs/"
WHERE type = "spec"
FLATTEN parse_warnings
GROUP BY source_tool
SORT length(rows) DESC
```

---

## 9. CRITICAL PATH SPECS

Specs that are depended on by the most other specs.
These are your highest-risk items — if they slip, many things slip.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  length(filter(
    flatten(
      map(filter(pages("specs/"), (p) => contains(p.depends_on, this.id)),
          (p) => p.depends_on)
    ),
    (d) => d = this.id
  )) AS "Downstream Count"
FROM "specs/"
WHERE type = "spec"
SORT title ASC
```

---

## 10. LEAF SPECS (NO DEPENDENTS)

Specs nothing depends on. Safe to reorder or deprioritize.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  goal AS "Goal"
FROM "specs/"
WHERE type = "spec"
AND !contains(flatten(map(filter(pages("specs/"), (p) => p.type = "spec"), (p) => p.depends_on)), id)
SORT status ASC
```

---

## 11. DEPENDENCY CHAIN (replace ID)

Full upstream chain for a specific spec.
Replace `feat-auth-001` with the spec ID you're investigating.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  goal AS "Goal"
FROM "specs/"
WHERE type = "spec"
AND (id = "feat-auth-001"
     OR contains(depends_on, "feat-auth-001"))
SORT status ASC
```

---

## 12. RECENTLY IMPORTED

What came in this week. Good for morning review.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "From",
  derived_from AS "Raw Source",
  length(parse_warnings) AS "Warnings"
FROM "specs/"
WHERE type = "spec"
AND imported_at >= date(today) - dur(7 days)
SORT imported_at DESC
```

---

## 13. RAW IMPORT NODES WITHOUT IR DERIVATIVES

Orphaned raw imports — parsed but no IR node created.
Should not happen. Indicates a parser failure.

```dataview
TABLE
  source_tool AS "Tool",
  source_files AS "Files",
  imported_at AS "Imported"
FROM "specs/"
WHERE type = "external-spec"
AND !any(filter(pages("specs/"), (p) => p.derived_from = this.id))
SORT imported_at DESC
```

---

## 14. EMIT COVERAGE MAP

Which specs have been emitted to which tools.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "Source",
  emit_targets.tool AS "Emitted To",
  emit_targets.emitted_at AS "When"
FROM "specs/"
WHERE type = "spec"
AND length(emit_targets) > 0
FLATTEN emit_targets
SORT emit_targets.emitted_at DESC
```

---

## 15. NEVER EMITTED

Specs that exist in IR but have never been sent to any tool.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  source_tool AS "Origin Tool",
  imported_at AS "Imported"
FROM "specs/"
WHERE type = "spec"
AND (length(emit_targets) = 0 OR !emit_targets)
AND status != "deprecated"
SORT imported_at ASC
```

---

## 16. DEPRECATED SPECS

Retired specs with their replacements.
Keep visible — they're provenance.

```dataview
TABLE
  title AS "Deprecated Spec",
  supersedes AS "Was Superseded By",
  source_tool AS "Tool",
  imported_at AS "Original Import"
FROM "specs/"
WHERE type = "spec"
AND status = "deprecated"
SORT imported_at DESC
```

---

## 17. SPECS MISSING ACCEPTANCE CRITERIA

These are incomplete specs. Should not be in `ready` or `in_progress`.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  source_tool AS "Tool"
FROM "specs/"
WHERE type = "spec"
AND (length(acceptance_criteria) = 0 OR !acceptance_criteria)
SORT status ASC
```

---

## 18. SPECS WITH UNVERIFIABLE CRITERIA

Criteria marked `verifiable: false` require human judgment to sign off.
Surface these before marking done.

```dataview
TABLE
  title AS "Spec",
  acceptance_criteria.description AS "Criterion",
  status AS "Status"
FROM "specs/"
WHERE type = "spec"
FLATTEN acceptance_criteria
WHERE acceptance_criteria.verifiable = false
SORT title ASC
```

---

## 19. DRAFT SPECS OLDER THAN 14 DAYS

Drafts going stale. Either advance them or deprecate.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "Tool",
  imported_at AS "Created",
  date(today) - imported_at AS "Age"
FROM "specs/"
WHERE type = "spec"
AND status = "draft"
AND imported_at < date(today) - dur(14 days)
SORT imported_at ASC
```

---

## 20. SPECS WITHOUT OUT_OF_SCOPE

Out-of-scope is the field teams fight about most.
Flag any spec missing it.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  source_tool AS "Tool"
FROM "specs/"
WHERE type = "spec"
AND (length(out_of_scope) = 0 OR !out_of_scope)
AND status != "deprecated"
SORT status ASC
```

---

## 21. CROSS-TOOL TRANSLATION MAP

Specs that were imported from one tool and emitted to another.
This is the core value prop of IronSpec made visible.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "Origin",
  emit_targets.tool AS "Emitted To",
  length(parse_warnings) AS "Parse Warns",
  length(emit_warnings) AS "Emit Warns"
FROM "specs/"
WHERE type = "spec"
AND emit_targets.tool != source_tool
FLATTEN emit_targets
SORT source_tool ASC
```

---

## 22. SPECS BY AUTHOR

Team contribution view. Who's owning what.

```dataview
TABLE rows.file.link AS "Specs", length(rows) AS "Count"
FROM "specs/"
WHERE type = "spec"
AND author != ""
GROUP BY author
SORT length(rows) DESC
```

---

## 23. IN-PROGRESS SPECS WITH UNRESOLVED ERRORS

The dangerous combination — being built against a broken spec.

```dataview
TABLE
  title AS "Spec",
  source_tool AS "Tool",
  parse_warnings.field AS "Error Field",
  parse_warnings.message AS "Error"
FROM "specs/"
WHERE type = "spec"
AND status = "in_progress"
FLATTEN parse_warnings
WHERE parse_warnings.severity = "error"
SORT title ASC
```

---

## 24. SCHEMA VERSION AUDIT

Check for specs written against old schema versions.
Run after every schema version bump.

```dataview
TABLE rows.file.link AS "Specs", length(rows) AS "Count"
FROM "specs/"
WHERE type = "spec"
GROUP BY schema_version
SORT schema_version ASC
```

---

## 25. FULL MILESTONE HEALTH

Replace `phase-1` with your milestone prefix.
Complete health view for a single milestone in one shot.

```dataview
TABLE
  title AS "Spec",
  status AS "Status",
  length(acceptance_criteria) AS "Criteria",
  length(filter(parse_warnings, (w) => w.severity = "error")) AS "Errors",
  length(filter(parse_warnings, (w) => w.severity = "warn")) AS "Warns",
  length(emit_targets) AS "Emits"
FROM "specs/"
WHERE type = "spec"
AND contains(id, "phase-1")
SORT status ASC
```

---

## BONUS — Warning Triage Queue

Sorted by severity for systematic triage. Work errors first, then warns.

```dataview
TABLE
  title AS "Spec",
  parse_warnings.severity AS "Severity",
  parse_warnings.field AS "Field",
  parse_warnings.message AS "Message"
FROM "specs/"
WHERE type = "spec"
FLATTEN parse_warnings
WHERE parse_warnings.severity != "info"
SORT choice(parse_warnings.severity = "error", 0, 1) ASC, title ASC
```
