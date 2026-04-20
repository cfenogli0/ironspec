---
description: Translate spec-driven development artifacts between tools via canonical IR. Parses GSD and SpecKit specs into IR nodes and files them in the vault.
agent: sonnet
tools: [Read, Write, Bash, MCP]
---

# spec-translate

Translates spec-driven development artifacts between GSD, SpecKit, and native
IronSpec IR format. Files output as Cortex DAG nodes in the vault.

## Usage

```
spec-translate <source-path> [options]

Options:
  --from <tool>        Source tool: gsd | speckit | auto (default: auto)
  --to <tool>          Target tool: gsd | speckit | ir-only (default: ir-only)
  --granularity <g>    gsd only: phase | slice (default: phase)
  --dry-run            Parse and validate without writing to vault
  --no-emit            Parse to IR only, do not emit to target tool
  --model <m>          Override model: haiku | sonnet (default: per task)
```

## Environment

```bash
source ~/.acme-platform
source "$ACME_PLATFORM_DIR/config/secrets/acme-platform.env"
assert_vault_access "$VAULT_PATH"
```

## Workflow

### Step 1 — Detection (haiku)

Detect source tool format automatically if `--from auto`:
- Check for `.planning/ROADMAP.md` → GSD
- Check for `.specify/specification.md` → SpecKit
- Check for `schema_version` in frontmatter → native IR
- Unknown → error with format hint

### Step 2 — Parse (haiku for structure, sonnet for ambiguous fields)

Run the appropriate parser:

```bash
cd "$ACME_PLATFORM_DIR"
python -m ironspec.parsers.gsd "$SOURCE_PATH" \
  --vault-path "$VAULT_PATH" \
  --granularity "$GRANULARITY" \
  --output-dir "$VAULT_PATH/specs/imports/"
```

Model routing:
- Haiku handles: field extraction, format detection, checklist parsing, status inference
- Sonnet handles: ambiguous goal extraction, discuss phase distillation, multi-paragraph context synthesis
- No Opus — if a spec is complex enough to need Opus reasoning, the spec itself needs to be rewritten

### Step 3 — Validate IR

After parsing, validate every generated IR node:

```bash
python -m ironspec.validate "$IR_NODE_PATH"
```

Validation checks:
- Required fields present
- `id` format valid
- `acceptance_criteria` non-empty
- `derived_from` points to existing raw import node
- `schema_version` matches current schema
- `depends_on` IDs exist in vault (warn if not — stub nodes acceptable)

If validation fails with error severity: stop. Report. Do not file to vault.
If validation fails with warn severity: file to vault. Generate warning report node.

### Step 4 — File to Vault

```bash
# File raw import node
cp "$RAW_NODE_PATH" "$VAULT_PATH/specs/imports/raw/"

# File IR node(s)
cp "$IR_NODE_PATH" "$VAULT_PATH/specs/"

# File warning report if warnings exist
if [ "$WARNING_COUNT" -gt 0 ]; then
  cp "$WARNING_REPORT_PATH" "$VAULT_PATH/specs/warnings/"
fi
```

### Step 5 — DAG Wiring

After filing, create wikilink edges:

For each IR node:
1. Open the IR node file
2. Verify `derived_from` wikilink points to the raw import node
3. Verify `depends_on` wikilinks point to existing vault nodes
4. For any `depends_on` ID not in vault: create a stub node with status: draft

Stub node format:
```yaml
---
id: <missing-id>
title: "Stub: <missing-id>"
type: spec
status: draft
tags: [stub, unresolved-dependency]
---
# Stub: <missing-id>

This spec was referenced as a dependency but does not exist in the vault.
Create the actual spec and remove this stub.
```

### Step 6 — Emit (if --to specified)

```bash
python -m ironspec.emitters.<target_tool> "$IR_NODE_PATH" \
  --output-dir "$OUTPUT_DIR"
```

After emit:
- Update `emit_targets` in IR node frontmatter
- File emit record node to `$VAULT_PATH/specs/emit-records/`

### Step 7 — Session Output

Write summary to vault, not stdout:

```bash
OUTPUT_FILE="$VAULT_PATH/specs/session-reports/spec-translate-$(date +%Y%m%d%H%M%S).md"
```

Output format:
```markdown
# spec-translate Session Report

Date: {{timestamp}}
Source: {{source_path}}
Source Tool: {{source_tool}}

## Nodes Created

- Raw import: [[{{raw_node_id}}]]
{{#each ir_nodes}}
- IR node: [[{{id}}]] — {{title}} ({{status}})
{{/each}}

## Warnings Summary

| Severity | Count |
|---|---|
| Error | {{error_count}} |
| Warn | {{warn_count}} |
| Info | {{info_count}} |

{{#if errors}}
## Errors (action required)
{{#each errors}}
- `{{field}}` in [[{{spec_id}}]]: {{message}}
{{/each}}
{{/if}}

## Next Steps

{{#if errors}}
- [ ] Resolve all error-severity warnings before using these specs
{{/if}}
{{#if warnings}}
- [ ] Review warn-severity warnings in [[warning-report-{{timestamp}}]]
{{/if}}
- [ ] Verify dependency stubs if any were created
- [ ] Run /gsd:verify-work after implementing against these specs
```

---

## Error Handling

**Vault access failure**: `assert_vault_access` exits non-zero → skill stops, reports clearly.

**Parser crash**: catch exception, write crash report to vault, do not partially file.

**Validation error on all nodes**: stop before filing any node. Report all errors.

**Partial validation failure** (some nodes error, some pass): file passing nodes only.
Report which nodes were not filed and why.

**Missing dependencies**: create stubs, continue. Never block on missing deps.

---

## Model Cost Reference

Typical token usage per translation:
- Haiku (detection + structure): ~2,000 tokens
- Sonnet (ambiguous field resolution, 1-2 fields): ~4,000 tokens
- Full GSD phase-level parse: ~6,000 tokens total
- Full SpecKit 3-feature parse: ~10,000 tokens total

Default to haiku-only for clean specs with explicit sections.
Escalate to sonnet only when haiku confidence < 0.7 on a required field.

---

## Project Firebird Integration

This skill follows standard Project Firebird conventions:

1. Sources `~/.acme-platform` and `config/secrets/acme-platform.env`
2. Calls `assert_vault_access "$VAULT_PATH"` before any file operation
3. Writes output to vault — no stdout dumps as primary output
4. Session report filed to vault under `specs/session-reports/`
5. Machine identity (`MACHINE_ID`) logged in session report for audit trail

The skill operates on the execution layer and produces knowledge layer artifacts.
It never modifies the execution layer files.
