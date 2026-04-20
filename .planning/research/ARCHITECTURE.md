# Architecture Research — IronSpec

## System Overview

IronSpec has four distinct layers with clear boundaries:

```
┌─────────────────────────────────────────────────┐
│                  Skill Layer                     │
│  Claude Code skill (spec-translate)              │
│  LLM-assisted ambiguous field resolution         │
│  Project Firebird integration                     │
├─────────────────────────────────────────────────┤
│                  CLI Layer                        │
│  click commands: validate, translate, emit        │
│  Orchestrates core library calls                  │
│  Human-facing output formatting                   │
├─────────────────────────────────────────────────┤
│                  Core Library                     │
│  IR model (pydantic), validation, parsers,        │
│  emitters, vault writer, provenance tracker       │
│  Pure Python — no LLM calls                       │
├─────────────────────────────────────────────────┤
│                  Storage Layer                    │
│  Obsidian vault (markdown + frontmatter)          │
│  Dataview queries for traversal                   │
│  Wikilinks for DAG edges                          │
└─────────────────────────────────────────────────┘
```

**Key boundary rule:** LLM calls ONLY in the skill layer. Everything below is deterministic, testable, reproducible. This is what makes standalone (non-LLM) use possible.

## Core Library Components

### IR Model (`ironspec.models`)

```
IRDocument (pydantic BaseModel)
├── Identity: id, title, version, schema_version, type
├── Intent: goal, context
├── Acceptance: acceptance_criteria[]
├── Scope: in_scope[], out_of_scope[], constraints[]
├── Relationships: depends_on[], related[], derived_from,
│                  supersedes, governed_by[]
├── State: status, blocked_by
├── Provenance: source_tool, source_file, imported_at,
│               last_validated, author
├── Emit: emit_targets[]
├── Warnings: parse_warnings[], emit_warnings[]
└── Extensions: extensions{}
```

ConstitutionNode extends the same base but with `type: constitution` and different required fields (principles instead of acceptance_criteria).

### Validators (`ironspec.validate`)

Two levels:
1. **Schema validation**: pydantic handles field types, required fields, enums
2. **Semantic validation**: custom validators for cross-field rules, relationship integrity, warning consistency

### Parsers (`ironspec.parsers`)

Plugin architecture — each tool gets its own parser module:

```
ironspec/parsers/
├── __init__.py      ← registry, auto-detection
├── base.py          ← BaseParser ABC
├── gsd.py           ← GSD parser
└── speckit.py       ← SpecKit parser
```

**BaseParser contract:**
```python
class BaseParser(ABC):
    @abstractmethod
    def detect(self, path: Path) -> float:
        """Return confidence 0.0-1.0 that path is this tool's format."""

    @abstractmethod
    def parse(self, path: Path) -> list[IRDocument]:
        """Parse source into IR documents. Creates raw import nodes."""

    @abstractmethod
    def warning_taxonomy(self) -> list[WarningType]:
        """Return all known warning types for this parser."""
```

Auto-detection: run all registered parsers' `detect()` methods, use highest confidence. Ties or low confidence → warn user.

### Emitters (`ironspec.emitters`)

Same plugin pattern:

```
ironspec/emitters/
├── __init__.py      ← registry
├── base.py          ← BaseEmitter ABC
├── gsd.py           ← GSD emitter
└── speckit.py       ← SpecKit emitter
```

**BaseEmitter contract:**
```python
class BaseEmitter(ABC):
    @abstractmethod
    def emit(self, doc: IRDocument, output: Path) -> EmitResult:
        """Emit IR document to target format."""

    @abstractmethod
    def warning_taxonomy(self) -> list[WarningType]:
        """Return all known warning types for this emitter."""
```

### Vault Writer (`ironspec.vault`)

Handles filing nodes to Obsidian vault:

```
ironspec/vault/
├── __init__.py
├── writer.py        ← file IR/raw/constitution nodes to vault paths
├── linker.py        ← create wikilinks for relationship edges
└── guard.py         ← assert_vault_access boundary enforcement
```

**Vault path conventions:**
```
$VAULT_PATH/specs/
├── imports/raw/     ← raw import nodes
├── constitutions/   ← constitution nodes
├── warnings/        ← warning report nodes
└── *.md             ← IR spec nodes (flat, not nested)
```

### Provenance Tracker (`ironspec.provenance`)

Manages the supersedes chain and drift detection:

```python
def create_raw_import(source: Path, tool: str) -> RawImportNode
def check_drift(raw_import: RawImportNode, source: Path) -> DriftResult
def supersede(old: IRDocument, new: IRDocument) -> IRDocument  # sets supersedes + deprecates old
```

## Data Flow

### Parse Flow
```
Source Spec Directory
    │
    ▼ detect() — identify tool
Parser.parse()
    │
    ├──► RawImportNode (verbatim source, checksum)
    │       │
    │       ▼ write to vault/specs/imports/raw/
    │
    └──► list[IRDocument] (one per feature)
            │
            ├──► validate() — schema + semantic
            │
            ├──► check for existing IR node (supersedes chain)
            │
            └──► write to vault/specs/
```

### Emit Flow
```
IRDocument
    │
    ▼ Emitter.emit()
Target format files
    │
    ├──► emit_warnings written back to IR document
    │
    ├──► provenance footer injected
    │
    └──► origin marker written (for re-import lineage)
```

### Round-Trip Flow
```
Source ──► parse ──► IR(v1) ──► emit ──► target ──► parse ──► IR(v2)
                                                                │
                                                                ▼
                                                        diff(v1, v2)
                                                                │
                                                    every diff explained
                                                    by warning? ──► PASS
```

## Build Order (Suggested)

The dependency graph dictates build order:

1. **IR Model + Validation** — everything depends on this
2. **Validation Script** — proves schema is right before parsers
3. **Raw Import + Provenance** — parsers need these
4. **GSD Parser + Emitter** — first translation pair
5. **SpecKit Parser + Emitter** — second translation pair
6. **Vault Writer + Linker** — needs working parsers to have nodes to file
7. **CLI Layer** — orchestrates everything above
8. **Skill Layer** — wraps CLI with LLM assistance

Phases 4 and 5 are independent and could run in parallel if desired.

## Key Architectural Patterns

### Parser as Plugin
Adding a new tool (BMAD, OpenSpec) means:
1. Create `ironspec/parsers/bmad.py` implementing `BaseParser`
2. Register in `parsers/__init__.py`
3. Document warning taxonomy
4. Add test fixtures

No changes to core model, CLI, or vault writer. This is the extensibility story.

### Warnings as First-Class Data
Warnings aren't log messages — they're structured data on the IR document. They travel with the document through the pipeline. This means:
- Warnings are testable (assert specific warnings on specific inputs)
- Warnings are queryable in the vault (Dataview: "show me all specs with error-severity warnings")
- Warnings persist (not lost when the CLI exits)

### Vault as Graph Database
The vault stores nodes as markdown files with YAML frontmatter. Relationships are wikilinks. Dataview queries traverse the graph. This means:
- No separate database to manage
- Human-readable in any text editor
- Obsidian provides visualization for free
- Backup is just file copy

Trade-off: no ACID, no concurrent writes, no query optimization. Acceptable for a personal/team tool at this scale.

## Patterns from Existing IR Systems

### LLVM IR
- Strict type system — every value has a type, validated at parse time
- **Applicable:** Pydantic strict mode mirrors this for IR fields

### Protocol Buffers / FlatBuffers
- Schema-first design — the .proto file IS the source of truth
- **Applicable:** IR schema doc → pydantic model is the same pattern

### OpenAPI / JSON Schema
- Schema versioning with compatibility rules
- **Applicable:** `schema_version` field + semver policy

### W3C PROV Data Model (PROV-DM)
- Standard for provenance representation in knowledge systems
- Defines: Entity (thing), Activity (transformation), Agent (who/what did it)
- **Applicable to cross-tool provenance:** An IR node is an Entity. A parse/emit is an Activity. The parser is an Agent. The `derived_from` relationship maps to `wasDerivedFrom` in PROV.
- **Research flag:** PROV-DM may offer a better model for cross-tool re-import provenance than ad-hoc supersedes chains. Worth investigating in Phase 1.
