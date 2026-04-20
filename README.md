# IronSpec

Canonical intermediate representation for spec-driven development artifacts.

Translates between GSD, SpecKit, and native IR format. Files output as Cortex
DAG nodes in an Obsidian vault. Zero silent losses.

---

## What It Is

Spec-driven development tools (GSD, SpecKit, BMAD, OpenSpec) all express the
same underlying concepts differently. IronSpec defines a canonical IR that all
tools map to and from, making specs portable across tools and teams.

```
GSD ROADMAP.md ──────┐
                      ├──▶ Canonical IR ──▶ SpecKit .specify/
SpecKit spec.md ──────┘         │
                                │
                                ▼
                        Obsidian Vault
                        (Cortex DAG nodes)
```

Every loss is explicit. Every translation produces warnings where data couldn't
be preserved. The vault stores both the raw import (provenance) and the
normalized IR (queryable knowledge).

---

## Quick Start

```bash
pip install -e .

# Translate a GSD project to IR, file in vault
spec-translate ./.planning --from gsd

# Translate and emit to SpecKit
spec-translate ./.planning --from gsd --to speckit --output ./output/

# Dry run (parse and validate only)
spec-translate ./.planning --dry-run
```

---

## Project Structure

```
ironspec/
├── .planning/          GSD project spec for IronSpec itself
│   ├── ROADMAP.md
│   └── phases/
├── docs/
│   ├── ir-schema.md    The canonical IR schema definition
│   ├── parser-gsd.md   GSD parser spec and field mapping
│   ├── parser-speckit.md
│   ├── emitters.md     GSD + SpecKit emitter specs
│   └── validation-protocol.md  Gate 1/2/3 process
├── obsidian/
│   └── templates/      Obsidian templates for all node types
├── queries/
│   └── dataview-queries.md  25+ Dataview queries
├── skills/
│   └── spec-translate.md  Claude Code skill (Project Firebird)
└── src/
    └── ironspec/       Python package
```

---

## IR Schema (abbreviated)

```yaml
id: feat-auth-001
title: User authentication
version: 0.1.0
schema_version: 0.1.0
goal: "Users can authenticate with email and password"
context: "Required for any protected route. Blocks 6 downstream specs."
acceptance_criteria:
  - description: "JWT issued on successful login"
    verifiable: true
    verification_method: "integration test"
  - description: "Invalid credentials return 401"
    verifiable: true
    verification_method: "unit test"
in_scope: ["email/password auth", "JWT issuance"]
out_of_scope: ["OAuth", "SSO", "2FA"]
constraints: ["Must use existing users table"]
depends_on: [feat-db-001]
derived_from: raw-gsd-myrepo-20260325120000
status: ready
source_tool: gsd
parse_warnings: []
emit_warnings: []
```

---

## Vault Setup

1. Copy `obsidian/templates/` to `$VAULT_PATH/templates/ironspec/`
2. Copy `queries/dataview-queries.md` to `$VAULT_PATH/ironspec/queries.md`
3. Set `VAULT_PATH` in `config/secrets/acme-platform.env`
4. Install `skills/spec-translate.md` to `$ACME_PLATFORM_DIR/agents/`
5. Run: `/spec-translate <path-to-spec>`

---

## Philosophy

The IR is the product. Parsers and emitters are adapters.
The vault is the knowledge layer. The skill is the execution layer.
Nothing crosses those boundaries without an explicit interface.
