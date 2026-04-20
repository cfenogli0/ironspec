# Phase 6: Claude Code Skill - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md -- this log preserves the alternatives considered.

**Date:** 2026-04-19
**Phase:** 06-claude-code-skill
**Areas discussed:** Skill execution model, Session & crash reports, Dry-run behavior, Project Firebird alignment

---

## Skill Execution Model

### Q1: Shell wrapper vs LLM-augmented vs hybrid?

| Option | Description | Selected |
|--------|-------------|----------|
| Shell wrapper | Skill calls `ironspec translate` and `ironspec vault write`. All logic in Python. No LLM reasoning. | |
| LLM-augmented | Skill uses Claude to resolve ambiguous fields during parsing. Haiku/sonnet model routing. | |
| Hybrid | Shell wrapper by default, skill can optionally invoke Claude for specific edge cases. | x |

**User's choice:** Hybrid
**Notes:** Default to Python pipeline, LLM only when needed.

### Q2: LLM escalation trigger?

| Option | Description | Selected |
|--------|-------------|----------|
| Error-severity only | LLM invoked only on error-severity warnings on required fields. | x |
| Configurable threshold | User sets severity threshold for LLM involvement. | |
| You decide | Claude's discretion. | |

**User's choice:** Error-severity only

### Q3: New translate CLI command or orchestrate existing?

| Option | Description | Selected |
|--------|-------------|----------|
| New translate command | `ironspec translate <path>` combines full pipeline. Usable standalone. | x |
| Orchestrate existing | Skill chains separate commands. No new CLI command. | |

**User's choice:** New translate command

---

## Session & Crash Reports

### Q4: Where do session reports go?

| Option | Description | Selected |
|--------|-------------|----------|
| Both vault + terminal | Filed to vault AND concise summary in terminal. | x |
| Vault only | Filed to vault. Terminal shows minimal status. | |
| Terminal only | Printed to terminal. No vault filing. | |

**User's choice:** Both vault + terminal

### Q5: Crash handling approach?

| Option | Description | Selected |
|--------|-------------|----------|
| Write-last pattern | Parse/validate in memory. Write only on full success. No rollback needed. | x |
| Write-then-rollback | Write progressively, delete on crash. | |
| You decide | Claude's discretion. | |

**User's choice:** Write-last pattern

---

## Dry-Run Behavior

### Q6: What does --dry-run show?

| Option | Description | Selected |
|--------|-------------|----------|
| Full preview | Parse + validate + show nodes, vault paths, warnings. Everything except writes. | x |
| Minimal validation | Parse + validate only. Pass/fail and warning list. | |
| You decide | Claude's discretion. | |

**User's choice:** Full preview

---

## Environment & Vault Path

### Q7: Project Firebird alignment?

User interrupted the question to clarify: no Project Firebird dependency at all. The vault is just a directory of markdown files. Fully standalone.

### Q8: How to resolve vault path?

| Option | Description | Selected |
|--------|-------------|----------|
| --vault-path flag only | Required flag, explicit every time. | |
| Flag with env fallback | --vault-path flag, falls back to IRONSPEC_VAULT_PATH env var. | x |
| Config file | .ironspec.toml with flag override. | |

**User's choice:** Flag with env fallback

---

## Claude's Discretion

- Skill file structure and installation mechanism
- Terminal output formatting
- Session report markdown structure
- LLM escalation UX
- Whether translate command supports --json output flag

## Deferred Ideas

- W3C PROV-DM provenance model (v2)
- Vault integrity check command (v2)
- LLM-augmented parsing for all severity levels
- Config file for vault path defaults
