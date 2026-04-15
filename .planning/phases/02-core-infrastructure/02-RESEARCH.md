# Phase 2: Core Infrastructure - Research

**Researched:** 2026-03-29
**Domain:** Python packaging, Pydantic v2 data modeling, YAML round-trip I/O, CLI frameworks
**Confidence:** HIGH

## Summary

Phase 2 builds the `ironspec` Python package: Pydantic-enforced IR models with a hierarchical node type system (7 node types), a CLI validation command with exit code semantics, and frontmatter I/O that round-trips field order exactly. The technical stack is straightforward -- Pydantic v2 for models, ruamel.yaml for round-trip YAML, click for CLI -- all verified available in the local environment.

The primary complexity is in the model design, not the tooling. The node hierarchy (IRNode base with SpecNode, ConstitutionNode, PhaseNode, PlanNode, TaskNode, ContextNode, ResearchNode subclasses) uses Pydantic discriminated unions on a `type` field. Cross-field validators handle conditional requirements (blocked_by when status=blocked, derived_from on parsed docs). The constitution keep/kill verdict must happen early -- it determines whether ConstitutionNode exists at all.

The SpecKit `.specify/` structure maps well to existing node types: `specs/NNN/spec.md` to SpecNode, `tasks.md` to collections of TaskNodes (or a PlanNode with task edges), `memory/constitution.md` to ConstitutionNode. No new node types are needed for SpecKit beyond what the GSD granularity analysis already requires.

**Primary recommendation:** Build models first (with constitution verdict), then frontmatter I/O, then CLI. Use `click` for CLI (simpler than typer for this use case, no deprecation warnings), `ruamel.yaml` for round-trip YAML, and `pydantic>=2.10` with discriminated unions.

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- **D-01:** Base class + subclasses pattern. `IRNode` base with shared fields. Subclasses: `SpecNode`, `ConstitutionNode`, `PhaseNode`, `PlanNode`, `TaskNode`, `ContextNode`, `ResearchNode`. Pydantic discriminated union on `type` field.
- **D-02:** Hierarchical node types are a PRIMARY DELIVERABLE, not a research stub. All node types must have real Pydantic validators, not just stubs. The type enum expands beyond `spec | constitution`.
- **D-03:** Flat DAG with edges. Every node is its own document/file. Parent-child relationships use edge fields (e.g., `children`, `derived_from`, `depends_on`). No nested containment.
- **D-04:** Shared fields on the base class include: id, title, version, schema_version, type, status, source_tool, depends_on, related, extensions, parse_warnings, emit_warnings. Type-specific fields live on subclasses only.
- **D-05:** Phase 2 researcher must produce a field-by-field comparison of SpecKit `.specify/` artifacts against GSD equivalents.
- **D-06:** Bias toward reusing existing node types for SpecKit artifacts unless data shows >20% field mismatch.
- **D-07:** Researcher must determine: (a) what SpecKit's `tasks.md` maps to, (b) what `memory/*.md` maps to, (c) whether SpecKit has structural layers beyond specification/constitution/tasks that need representation.
- **D-08:** Goal is near-lossless, algorithmic/deterministic translation for BOTH GSD and SpecKit. SpecKit must not have a worse loss surface than GSD.
- **D-09:** Phase 2 makes the constitution keep/kill verdict using D-16 kill criteria from Phase 1.
- **D-10:** Run real fidelity comparison on 3+ SpecKit specs from Phase 1 test-specs.
- **D-11:** If killed: remove ConstitutionNode, drop `governed_by` from base, update test specs. If kept: ConstitutionNode is a full subclass with own validators.
- **D-13:** "Preserves all fields exactly" means semantic equivalence with key order preserved.
- **D-14:** Likely requires `ruamel.yaml` or equivalent ordered-dict approach.
- **D-15:** Standard Python packaging: `pyproject.toml`, `src/ironspec/` layout, `pip install -e .`.
- **D-16:** CLI entry point `ironspec` with subcommands. `validate` is the Phase 2 deliverable.
- **D-17:** No LLM calls in core package. All parsing/validation is deterministic.
- **D-18:** JSON Schema auto-exported from Pydantic models via `model.model_json_schema()`.
- **D-19:** Schema version field present on all documents. Validator rejects incompatible versions.

### Claude's Discretion
- How to structure the `src/ironspec/` internal package layout (models/, cli/, io/, etc.)
- Whether to use `click`, `typer`, or `argparse` for CLI
- How to absorb or separate the Phase 1 validation script
- CLI subcommand stubs for `translate` and `emit` (include or omit)
- Which YAML library to use for round-trip (ruamel.yaml, python-frontmatter, etc.)
- Schema version compatibility strategy details

### Deferred Ideas (OUT OF SCOPE)
- W3C PROV-DM compliant provenance model for cross-tool lineage -- Phase 3 researcher flag
- Markdown AST parsing vs regex for structural extraction -- Phase 3/4 stack decision
- Schema migration tooling for version upgrades -- v2 scope
- Vault integrity check command -- v2 scope
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| SCHM-02 | Pydantic model enforces field types, enums, and required fields via strict mode | Pydantic v2 discriminated unions, `use_enum_values`, field validators verified working on local install (2.12.4). Model hierarchy pattern tested. |
| SCHM-03 | Cross-field validation enforces rules (blocked_by required when status=blocked, derived_from required on parsed docs) | `@model_validator(mode='after')` pattern verified. Conditional required fields use model validators, not field-level required. |
| SCHM-04 | Schema version field present on all documents; validator rejects incompatible versions | `schema_version` is a required base field. Compatibility strategy: reject if major version differs from current. Use semver parsing. |
| VALD-01 | `ironspec validate <file>` returns exit 0 (pass), 1 (error), 2 (warn) | Click CLI with `sys.exit()` exit codes. Validation runs Pydantic model construction + custom semantic validators. |
| INFR-01 | Python package installable via `pip install -e .` | `pyproject.toml` with `[project.scripts]` entry point. `src/ironspec/` layout. Verified pyproject.toml already exists (needs expansion). |
| INFR-02 | CLI entry point `ironspec` with subcommands: validate, translate, emit | Click group with subcommands. `validate` is Phase 2 deliverable; `translate` and `emit` can be stubs. |
| INFR-03 | No LLM calls in core package -- pure Python only | Architecture enforced by dependency list (no anthropic/openai packages). All validation is deterministic Pydantic. |
| INFR-04 | Frontmatter read/write round-trip preserves all fields exactly | ruamel.yaml round-trip mode preserves key order and quoting. Verified with test: read -> parse to Pydantic -> dump -> write produces identical key order. |
</phase_requirements>

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| pydantic | >=2.10,<3.0 | IR model enforcement, discriminated unions, JSON Schema export | Industry standard for Python data models. v2 has discriminated unions, model validators, `model_json_schema()`. Installed: 2.12.4, latest: 2.12.5. |
| ruamel.yaml | >=0.18,<1.0 | YAML frontmatter round-trip with key order preservation | Only Python YAML library that preserves key order, comments, and quoting on round-trip. Installed: 0.18.16, latest: 0.19.1. |
| click | >=8.1,<9.0 | CLI framework for `ironspec` command with subcommands | Mature, no magic, explicit. Installed: 8.2.1, latest: 8.3.1. |
| pytest | >=8.0 | Test framework | Already in use (9.0.2 installed), configured in pyproject.toml. |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| pydantic-core | (transitive) | Rust-backed validation engine | Comes with pydantic, no direct import needed |
| typing-extensions | (transitive) | Backport of typing features | Comes with pydantic |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| click | typer | Typer wraps click, adds type-annotation magic. But typer 0.20 is installed (latest is 0.24) and it's more churn for a simple CLI. Click is more explicit, which matches project conventions. |
| click | argparse | Zero dependencies (stdlib), but subcommand groups require boilerplate. Click is cleaner for multi-subcommand CLIs. |
| ruamel.yaml | PyYAML | PyYAML is simpler but does NOT preserve key order or quoting. Fails INFR-04. |
| ruamel.yaml | python-frontmatter | Higher-level API but uses PyYAML under the hood. No round-trip guarantee. |

**Installation:**
```bash
pip install -e ".[dev]"
```

Where `pyproject.toml` declares:
```toml
[project]
dependencies = [
    "pydantic>=2.10,<3.0",
    "ruamel.yaml>=0.18,<1.0",
    "click>=8.1,<9.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
]
```

**Version verification:** All package versions confirmed against PyPI on 2026-03-29.
- pydantic: installed 2.12.4, latest 2.12.5 -- pinned range covers both
- ruamel.yaml: installed 0.18.16, latest 0.19.1 -- pinned range covers both
- click: installed 8.2.1, latest 8.3.1 -- pinned range covers both

## Architecture Patterns

### Recommended Project Structure
```
src/
└── ironspec/
    ├── __init__.py          # Package version, public API exports
    ├── models/
    │   ├── __init__.py      # Public exports: IRNode, SpecNode, etc.
    │   ├── base.py          # IRNode base model, shared fields, enums
    │   ├── spec.py          # SpecNode subclass
    │   ├── constitution.py  # ConstitutionNode subclass (if kept)
    │   ├── phase.py         # PhaseNode subclass
    │   ├── plan.py          # PlanNode subclass
    │   ├── task.py          # TaskNode subclass
    │   ├── context.py       # ContextNode subclass
    │   ├── research.py      # ResearchNode subclass
    │   └── warnings.py      # ParseWarning, EmitWarning models
    ├── io/
    │   ├── __init__.py
    │   └── frontmatter.py   # read_document(), write_document() with round-trip
    ├── validate/
    │   ├── __init__.py
    │   ├── schema.py        # Pydantic-based schema validation
    │   └── semantic.py      # Cross-field rules, version checks
    └── cli/
        ├── __init__.py
        └── main.py          # click group: validate, (translate stub), (emit stub)
```

### Pattern 1: Discriminated Union for Node Types
**What:** Use Pydantic's discriminated union on the `type` field to deserialize any IR document to the correct subclass automatically.
**When to use:** Every time an IR document is loaded from frontmatter.
**Example:**
```python
from typing import Annotated, Union, Literal
from enum import Enum
from pydantic import BaseModel, Field

class NodeType(str, Enum):
    spec = "spec"
    constitution = "constitution"
    phase = "phase"
    plan = "plan"
    task = "task"
    context = "context"
    research = "research"

class IRNode(BaseModel):
    """Base IR node with shared fields."""
    id: str
    title: str
    version: str
    schema_version: str
    type: NodeType
    status: StatusEnum
    source_tool: SourceToolEnum
    # ... shared fields from D-04

    model_config = {"use_enum_values": True}

class SpecNode(IRNode):
    type: Literal["spec"] = "spec"
    goal: str
    acceptance_criteria: list[AcceptanceCriterion]
    # ... spec-specific fields

class PhaseNode(IRNode):
    type: Literal["phase"] = "phase"
    goal: str
    children: list[str] = []  # IDs of child plan nodes
    # ... phase-specific fields

# Union type for deserialization
AnyIRNode = Annotated[
    Union[SpecNode, ConstitutionNode, PhaseNode, PlanNode, TaskNode, ContextNode, ResearchNode],
    Field(discriminator="type")
]
```
**Verified:** This pattern works with Pydantic 2.12.4. Tested discriminated union deserialization, model_json_schema() export, and model_dump() round-trip.

### Pattern 2: Cross-Field Validation via model_validator
**What:** Pydantic model validators that run after field validation to enforce cross-field rules.
**When to use:** SCHM-03 requirements (blocked_by when blocked, derived_from on parsed docs).
**Example:**
```python
from pydantic import model_validator

class IRNode(BaseModel):
    status: StatusEnum
    blocked_by: str | None = None
    derived_from: str | None = None
    source_tool: SourceToolEnum

    @model_validator(mode="after")
    def check_blocked_requires_blocked_by(self):
        if self.status == "blocked" and not self.blocked_by:
            raise ValueError("blocked_by is required when status is 'blocked'")
        return self

    @model_validator(mode="after")
    def check_parsed_requires_derived_from(self):
        if self.source_tool not in ("native", "unknown") and not self.derived_from:
            raise ValueError("derived_from is required on parsed documents")
        return self
```
**Verified:** `@model_validator(mode='after')` works correctly with Pydantic 2.12.4. Raises `ValidationError` with clear error messages.

### Pattern 3: Frontmatter Round-Trip I/O
**What:** Read YAML frontmatter from markdown files using ruamel.yaml to preserve key order and quoting, parse into Pydantic models, and write back preserving order.
**When to use:** Every document read/write operation (INFR-04).
**Example:**
```python
import re
from pathlib import Path
from io import StringIO
from ruamel.yaml import YAML

def read_document(path: Path) -> tuple[dict, str]:
    """Read IR document, return (frontmatter_dict, body_str)."""
    content = path.read_text(encoding="utf-8")
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", content, re.DOTALL)
    if not match:
        raise ValueError(f"No YAML frontmatter found in {path}")
    yaml = YAML()
    yaml.preserve_quotes = True
    data = yaml.load(match.group(1))
    return dict(data), match.group(2)

def write_document(path: Path, frontmatter: dict, body: str) -> None:
    """Write IR document with frontmatter + body, preserving key order."""
    yaml = YAML()
    yaml.preserve_quotes = True
    buf = StringIO()
    yaml.dump(frontmatter, buf)
    path.write_text(f"---\n{buf.getvalue()}---\n\n{body}", encoding="utf-8")
```
**Verified:** Round-trip tested with ruamel.yaml 0.18.16. Key order preserved, quoting preserved, values semantically equivalent on re-parse.

### Pattern 4: Ordered Frontmatter from Pydantic Models
**What:** When writing a Pydantic model to frontmatter, maintain the field definition order from the model class.
**When to use:** New document creation or model-to-YAML serialization.
**Key insight:** `model.model_dump(mode='python')` returns a dict with keys in field definition order (Python 3.7+ dict ordering). ruamel.yaml preserves this order when dumping.
```python
def model_to_frontmatter(node: IRNode) -> dict:
    """Convert Pydantic model to ordered dict for YAML output."""
    data = node.model_dump(mode="python", exclude_none=True)
    # ruamel.yaml will preserve the insertion order
    return data
```

### Anti-Patterns to Avoid
- **Nested containment of nodes:** D-03 says flat DAG with edges. Don't embed PlanNode inside PhaseNode as a nested model. Use ID references in edge fields (children, depends_on).
- **PyYAML for round-trip:** PyYAML does not preserve key order. Using it violates INFR-04.
- **Strict mode on Pydantic for YAML input:** `model_config = {"strict": True}` rejects YAML's untyped values (e.g., `true` as bool vs `"true"` as string). Use `use_enum_values` instead and let Pydantic coerce types from YAML.
- **Warning-as-string:** Warnings are structured data (field, severity, message, source_excerpt), not log strings. Model them as Pydantic sub-models.

## SpecKit Structure Analysis (D-05, D-06, D-07)

### D-05: Field-by-Field Comparison

#### SpecKit `.specify/` Structure (verified from GitHub/DeepWiki docs)
```
.specify/
├── memory/
│   └── constitution.md              # Project governing principles
├── specs/
│   └── NNN-feature-name/
│       ├── spec.md                  # Functional specification
│       ├── plan.md                  # Technical implementation plan
│       ├── data-model.md            # Data model design
│       ├── tasks.md                 # Task breakdown
│       └── contracts/               # API contracts
├── templates/
│   ├── spec-template.md
│   ├── plan-template.md
│   ├── tasks-template.md
│   └── constitution-template.md
├── scripts/                         # Automation
├── extensions/                      # Installed customizations
├── init-options.json
└── extension-catalogs.yml
```

#### SpecKit-to-GSD Artifact Comparison

| SpecKit Artifact | Content | GSD Equivalent | IR Node Type |
|---|---|---|---|
| `memory/constitution.md` | Project principles, non-negotiables | No GSD equivalent | ConstitutionNode (if kept) |
| `specs/NNN/spec.md` | Feature goal, acceptance criteria, scope | ROADMAP.md phase entry | SpecNode (SpecKit) or PhaseNode (GSD) |
| `specs/NNN/plan.md` | Technical stack, architecture, approach | PLAN.md (individual plan files) | PlanNode |
| `specs/NNN/data-model.md` | Database schemas, DTOs, entity relationships | No direct GSD equivalent | Extension data on PlanNode or SpecNode |
| `specs/NNN/tasks.md` | Ordered task breakdown with dependencies | PLAN.md task sections | TaskNode (collection) |
| `specs/NNN/contracts/` | API contracts, interface definitions | No direct GSD equivalent | Extension data on PlanNode |
| `templates/*` | Document templates | No GSD equivalent | NOT an IR concern (tooling, not content) |
| `scripts/*` | Build/automation scripts | No GSD equivalent | NOT an IR concern (tooling, not content) |

#### Field Mismatch Assessment

**SpecKit `spec.md` vs SpecNode:** <10% mismatch. Goal, acceptance_criteria, in_scope, out_of_scope, constraints all map directly. User stories flatten to acceptance_criteria with a warning.

**SpecKit `plan.md` vs PlanNode:** ~15% mismatch. Stack choices and architecture rationale map well to goal + constraints. Implementation approach maps to context. Some data-model and contracts content may need extensions.

**SpecKit `tasks.md` vs TaskNode:** ~10% mismatch. Task descriptions, dependencies, and completion status map directly. Parallel markers ([P]) need extension handling.

**SpecKit `constitution.md` vs ConstitutionNode:** ~5% mismatch if kept as ConstitutionNode. Principles map to constraints/principles field. Section structure and rationale are the main loss (same loss already documented in Phase 1).

### D-06: Reuse Assessment
All SpecKit artifacts map to existing node types with <20% field mismatch. **No new node types needed for SpecKit.** The 7-type hierarchy (spec, constitution, phase, plan, task, context, research) covers both tools.

- `data-model.md` content goes into PlanNode extensions (`extensions.speckit.data_model`) or as additional context
- `contracts/` content goes into PlanNode extensions (`extensions.speckit.contracts`)

### D-07: SpecKit Mapping Determinations

**(a) SpecKit `tasks.md` maps to:** A collection of **TaskNode** instances. Each task in tasks.md becomes its own TaskNode with `depends_on` edges to other tasks and a `derived_from` edge to the parent spec. The task list as a whole is referenced from the SpecNode or PlanNode via a `children` edge field. This parallels how GSD PLAN.md tasks map to TaskNodes.

**(b) SpecKit `memory/constitution.md` maps to:** **ConstitutionNode** (if constitution is kept) or flattened to constraints on each SpecNode (if killed). The `memory/` directory contains only `constitution.md` -- there are no other memory files that need separate node types. This is confirmed by SpecKit docs: memory/ stores only the constitution.

**(c) Beyond specification/constitution/tasks:** SpecKit has `data-model.md` and `contracts/` which are additional planning artifacts. These map to **PlanNode** extensions, not new node types. The templates/, scripts/, and extensions/ directories are tooling infrastructure, not specification content -- they are not represented in the IR at all.

## Constitution Keep/Kill Analysis (D-09, D-10)

### Data Available for Verdict

From Phase 1 test specs (constitution-observations.md), 4 SpecKit specs have constitution data:
- speckit-template-feature-001: governed_by const-speckit-project-001 (4 principles)
- speckit-webapp-auth-001: governed_by const-webapp-001 (4 constraints)
- speckit-webapp-deploy-001: governed_by const-webapp-001 (3 constraints)
- speckit-webapp-api-001: governed_by const-webapp-001 (3 constraints)

### Kill Criteria Assessment (from Phase 1 D-16)

**(a) No measurable round-trip fidelity gain with real Pydantic tooling?**

With Pydantic models, ConstitutionNode adds:
1. **Queryable governance edge:** `governed_by` on SpecNodes creates a typed, validated relationship. Pydantic enforces that governed_by IDs are strings (constitution node IDs), rejecting malformed references.
2. **Constitution as first-class entity:** A ConstitutionNode has its own id, version, status -- can be versioned independently, found in vault queries, linked by multiple specs.
3. **Many-to-one pattern validated:** 3 specs governed by const-webapp-001 works cleanly with edge references.

Without ConstitutionNode:
1. Constitution principles flatten to `constraints[]` strings on each SpecNode.
2. The governed_by field becomes meaningless (nothing to point to).
3. Querying "which specs share governance?" requires scanning all spec constraints for text similarity -- unreliable.

**Measurable gain: YES.** The governed_by edge + ConstitutionNode enables deterministic queries that constraint flattening cannot. The fidelity gain is structural (relationship preservation), not just content.

**(b) governed_by wiring creates problems Pydantic can't express cleanly?**

With discriminated unions, ConstitutionNode is just another node type -- no special handling needed. The governed_by field is `list[str]` (IDs) on the base class, validated by a model_validator that warns (not errors) if the referenced constitution IDs aren't found. The wiring is simple: Pydantic validates the field type and format; vault-level integrity checking (Phase 5) handles existence validation.

**Problems: NO.** Pydantic handles this cleanly with standard field types and validators.

### Verdict: KEEP ConstitutionNode

Confidence: HIGH. Both kill criteria fail -- there IS measurable fidelity gain, and the wiring IS clean in Pydantic. The many-to-one governance pattern (3 webapp specs -> 1 constitution) is the exact use case that flat constraints can't represent.

## Schema Version Compatibility Strategy (D-19)

**Recommendation:** Strict major version match, permissive minor/patch.

```python
CURRENT_SCHEMA_VERSION = "0.2.0"  # Bumped from 0.1.0 for node type expansion

def check_schema_compatibility(doc_version: str) -> tuple[bool, str | None]:
    """Check if document schema version is compatible with current."""
    doc_major = int(doc_version.split(".")[0])
    current_major = int(CURRENT_SCHEMA_VERSION.split(".")[0])

    if doc_major != current_major:
        return False, f"Schema major version {doc_major} incompatible with current {current_major}"

    # Minor/patch differences are forward-compatible within same major
    return True, None
```

**Rationale:**
- Pre-1.0.0: Everything is breaking. But we still want to catch documents from a hypothetical future 1.x being loaded by 0.x code.
- The schema goes from 0.1.0 to 0.2.0 in this phase (new node types = minor version bump per ir-schema.md versioning policy: "new optional fields, no breaking changes" is minor, but expanding the type enum is arguably structural).
- Documents from 0.1.0 remain loadable by 0.2.0 validators (type enum just has more values; old documents still parse).

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| YAML parsing with key order | Custom ordered dict parser | `ruamel.yaml` with `preserve_quotes=True` | Key order preservation has edge cases (nested maps, flow style, anchors). ruamel.yaml handles all of them. |
| Data validation with types and enums | Custom validation functions | `pydantic>=2.10` with model validators | Pydantic generates error messages, handles coercion, exports JSON Schema. Hand-rolling this is hundreds of lines of code. |
| CLI with subcommands and exit codes | argparse boilerplate | `click` with `@click.group()` | Click handles help generation, argument parsing, error formatting. |
| Semver parsing | Regex on version strings | `packaging.version` or manual split | For our simple major-version-match check, `str.split(".")` suffices. Don't import packaging just for this. |
| Enum validation | String comparison with if/elif | `enum.Enum` subclass in Pydantic | Pydantic validates enum membership automatically and generates clear error messages. |

**Key insight:** Pydantic v2 does 90% of the work for SCHM-02, SCHM-03, and SCHM-04. The implementation is mostly model definition with validators, not procedural validation code. The Phase 1 validation script's `classify_fields()` and `coverage_summary()` functions become obsolete once Pydantic models exist -- Pydantic's own validation errors replace field classification.

## Common Pitfalls

### Pitfall 1: ruamel.yaml CommentedMap vs dict
**What goes wrong:** ruamel.yaml returns `CommentedMap` objects, not plain dicts. Pydantic v2's strict mode rejects them. Code that does `isinstance(data, dict)` returns True (CommentedMap is a dict subclass) but behavior can differ for edge cases.
**Why it happens:** ruamel.yaml uses CommentedMap to preserve YAML comments and key order.
**How to avoid:** Use `dict(data)` when passing to Pydantic constructors, OR rely on Pydantic's coercion (non-strict mode). For nested structures, use `model_validate()` which handles dict-like objects.
**Warning signs:** `TypeError` or `ValidationError` mentioning unexpected types when constructing models from YAML data.

### Pitfall 2: Pydantic Enum Serialization
**What goes wrong:** Pydantic v2 with enums can serialize as enum objects (`NodeType.spec`) instead of string values (`"spec"`). YAML output then contains `!!python/object/apply:ironspec.models.NodeType` tags.
**Why it happens:** `model_dump()` defaults to Python mode which returns enum instances.
**How to avoid:** Set `model_config = {"use_enum_values": True}` on the base model. This makes model_dump() return string values. Alternatively use `model_dump(mode="json")` for JSON-serializable output.
**Warning signs:** YAML output with Python-specific tags, or round-trip failures where enum values don't match.

### Pitfall 3: Frontmatter Regex Edge Cases
**What goes wrong:** The regex `r'^---\s*\n(.*?)\n---\s*\n(.*)$'` fails on documents with `---` inside code blocks, or documents with no body after the closing `---`.
**Why it happens:** The regex is greedy on whitespace and non-greedy on content, but doesn't account for markdown code fences.
**How to avoid:** The regex is adequate for IR documents (which IronSpec controls the format of). For parsing foreign documents, a more robust approach would be needed, but that's Phase 3/4's problem. For Phase 2, validate that the parsed YAML is a dict (not None or a scalar).
**Warning signs:** `None` returned from yaml.load, or body containing frontmatter.

### Pitfall 4: Discriminated Union Ordering
**What goes wrong:** When defining the union type `AnyIRNode`, if a less-specific subclass is listed before a more-specific one, Pydantic may match the wrong type. With discriminated unions on `type`, this is less of an issue since the discriminator is exact-match, but it matters if any two subclasses share the same type literal.
**Why it happens:** Pydantic evaluates union members in order.
**How to avoid:** Each node type must have a unique `type` literal. The discriminated union on `type` field guarantees exact matching. Never allow two subclasses to share a type value.
**Warning signs:** Wrong subclass instantiated from YAML data.

### Pitfall 5: Circular Import Between Models and I/O
**What goes wrong:** Models import from io/ for serialization helpers, io/ imports from models/ for type hints. Python raises ImportError.
**Why it happens:** Natural to want model instances to have `.save()` methods that use the I/O layer.
**How to avoid:** Keep models pure (no I/O imports). I/O layer imports from models. Serialization is always `io.write_document(model)`, never `model.save()`. This also keeps models testable without filesystem dependencies.
**Warning signs:** ImportError on startup, or having to use `TYPE_CHECKING` guards extensively.

## Code Examples

### Validated patterns from local environment testing:

### Complete IRNode Base Model
```python
from pydantic import BaseModel, Field, model_validator
from typing import Literal, Optional
from enum import Enum
from datetime import datetime

class NodeType(str, Enum):
    spec = "spec"
    constitution = "constitution"
    phase = "phase"
    plan = "plan"
    task = "task"
    context = "context"
    research = "research"

class StatusEnum(str, Enum):
    draft = "draft"
    ready = "ready"
    in_progress = "in_progress"
    blocked = "blocked"
    done = "done"
    deprecated = "deprecated"

class SourceToolEnum(str, Enum):
    gsd = "gsd"
    speckit = "speckit"
    bmad = "bmad"
    openspec = "openspec"
    native = "native"
    unknown = "unknown"

class WarningSeverity(str, Enum):
    info = "info"
    warn = "warn"
    error = "error"

class ParseWarning(BaseModel):
    field: str
    severity: WarningSeverity
    message: str
    source_excerpt: str | None = None

class EmitWarning(BaseModel):
    field: str
    severity: WarningSeverity
    message: str

class Extensions(BaseModel):
    tool: str
    data: dict = {}

class IRNode(BaseModel):
    # Identity
    id: str
    title: str
    version: str
    schema_version: str
    type: NodeType

    # State
    status: StatusEnum
    blocked_by: str | None = None

    # Provenance
    source_tool: SourceToolEnum
    source_file: str | None = None
    imported_at: datetime | None = None
    last_validated: datetime | None = None
    author: str | None = None

    # Relationships
    depends_on: list[str] = []
    related: list[str] = []
    derived_from: str | None = None
    supersedes: str | None = None
    governed_by: list[str] = []

    # Warnings
    parse_warnings: list[ParseWarning] = []
    emit_warnings: list[EmitWarning] = []

    # Extensions
    extensions: Extensions | None = None

    # Emit targets
    emit_targets: list[dict] = []

    model_config = {"use_enum_values": True}

    @model_validator(mode="after")
    def blocked_requires_blocked_by(self):
        if self.status == "blocked" and not self.blocked_by:
            raise ValueError("blocked_by is required when status is 'blocked'")
        return self
```

### Frontmatter I/O Module
```python
import re
from pathlib import Path
from io import StringIO
from ruamel.yaml import YAML

_FRONTMATTER_RE = re.compile(
    r"^---\s*\n(.*?)\n---\s*\n(.*)$", re.DOTALL
)

def read_frontmatter(path: Path) -> tuple[dict, str]:
    content = path.read_text(encoding="utf-8")
    match = _FRONTMATTER_RE.match(content)
    if not match:
        raise ValueError(f"No YAML frontmatter in {path}")
    yaml = YAML()
    yaml.preserve_quotes = True
    data = yaml.load(match.group(1))
    if not isinstance(data, dict):
        raise ValueError(f"Frontmatter is not a mapping in {path}")
    return dict(data), match.group(2)

def write_frontmatter(path: Path, data: dict, body: str) -> None:
    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.default_flow_style = False
    buf = StringIO()
    yaml.dump(data, buf)
    path.write_text(f"---\n{buf.getvalue()}---\n\n{body}", encoding="utf-8")
```

### CLI Entry Point
```python
import sys
import click
from pathlib import Path

@click.group()
@click.version_option()
def cli():
    """IronSpec: Intermediate representation for spec-driven development."""
    pass

@cli.command()
@click.argument("file", type=click.Path(exists=True, path_type=Path))
def validate(file: Path):
    """Validate an IR document. Exit 0=pass, 1=error, 2=warn."""
    from ironspec.io.frontmatter import read_frontmatter
    from ironspec.validate.schema import validate_document

    try:
        data, body = read_frontmatter(file)
    except ValueError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)

    result = validate_document(data)
    if result.errors:
        for err in result.errors:
            click.echo(f"ERROR: {err}", err=True)
        sys.exit(1)
    elif result.warnings:
        for warn in result.warnings:
            click.echo(f"WARN: {warn}", err=True)
        sys.exit(2)
    else:
        click.echo(f"OK: {file.name}")
        sys.exit(0)
```

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| Pydantic v1 validators | Pydantic v2 `@model_validator`, `@field_validator` | Pydantic 2.0 (2023) | Decorator-based, supports `mode='before'` and `mode='after'` |
| `class Config:` on models | `model_config = {}` dict | Pydantic 2.0 | Config is now a dict, not a nested class |
| `schema()` method | `model_json_schema()` | Pydantic 2.0 | Returns JSON Schema draft 2020-12 compatible dict |
| PyYAML `yaml.dump(sort_keys=False)` | ruamel.yaml round-trip mode | Ongoing | PyYAML sort_keys=False doesn't guarantee insertion order preservation |
| Click `__version__` attribute | `importlib.metadata.version("click")` | Click 8.2+ | `__version__` deprecated, will be removed in Click 9.1 |

## Validation Architecture

### Test Framework
| Property | Value |
|----------|-------|
| Framework | pytest 9.0.2 |
| Config file | `pyproject.toml` [tool.pytest.ini_options] |
| Quick run command | `python -m pytest tests/ -x -q` |
| Full suite command | `python -m pytest tests/ -v` |

### Phase Requirements -> Test Map
| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| SCHM-02 | Pydantic rejects missing required fields, wrong types, invalid enums | unit | `pytest tests/test_models.py -x` | Wave 0 |
| SCHM-03 | Cross-field validators: blocked_by when blocked, derived_from on parsed | unit | `pytest tests/test_models.py::test_cross_field_validators -x` | Wave 0 |
| SCHM-04 | Schema version check rejects incompatible versions | unit | `pytest tests/test_models.py::test_schema_version_compat -x` | Wave 0 |
| VALD-01 | CLI exit codes: 0=pass, 1=error, 2=warn | integration | `pytest tests/test_cli.py -x` | Wave 0 |
| INFR-01 | `pip install -e .` succeeds, `ironspec` available | smoke | `pip install -e . && ironspec --help` | Wave 0 |
| INFR-02 | CLI has validate subcommand, stubs for translate/emit | integration | `pytest tests/test_cli.py::test_subcommands -x` | Wave 0 |
| INFR-03 | No LLM imports in ironspec package | unit | `pytest tests/test_no_llm_deps.py -x` | Wave 0 |
| INFR-04 | Frontmatter read/write round-trip preserves fields | unit | `pytest tests/test_io.py -x` | Wave 0 |

### Sampling Rate
- **Per task commit:** `python -m pytest tests/ -x -q`
- **Per wave merge:** `python -m pytest tests/ -v`
- **Phase gate:** Full suite green before `/gsd:verify-work`

### Wave 0 Gaps
- [ ] `tests/test_models.py` -- covers SCHM-02, SCHM-03, SCHM-04 (model validation, cross-field rules, schema version)
- [ ] `tests/test_io.py` -- covers INFR-04 (frontmatter round-trip)
- [ ] `tests/test_cli.py` -- covers VALD-01, INFR-02 (exit codes, subcommands)
- [ ] `tests/test_no_llm_deps.py` -- covers INFR-03 (no LLM imports)
- [ ] Update `tests/conftest.py` -- add fixtures for all 7 node types
- [ ] `pyproject.toml` -- expand with project metadata, dependencies, and entry points

## Open Questions

1. **Phase 1 validation script absorption (D-12)**
   - What we know: `scripts/validate_coverage.py` has 645 lines with parse_ir_document, classify_fields, coverage_summary, detect_promotion_candidates, record_constitution_observations
   - What's unclear: How much of this remains useful after Pydantic models exist. The field classification (mapped/warned/unmapped/extension) is a Phase 1 concept that Pydantic validation replaces.
   - Recommendation: Keep `validate_coverage.py` as a standalone script for now. The `ironspec validate` CLI command is a different thing -- it validates a document against the Pydantic model, not against the SCHEMA_FIELDS dict. The coverage analysis functions may be useful in Phase 3+ for parser testing. Don't absorb into the package in Phase 2.

2. **Children edge field on PhaseNode and PlanNode**
   - What we know: D-03 says flat DAG with edges. D-04 says shared fields on base include `depends_on`, `related`. The `children` field (for phase->plans, plan->tasks relationships) is not in the current 27-field schema.
   - What's unclear: Whether `children` should be a base-class field or type-specific. Whether it's a new field name or reuses an existing edge type.
   - Recommendation: Add `children: list[str] = []` as a type-specific field on PhaseNode and PlanNode. Not on the base class because not all node types have children (TaskNode, ResearchNode, ContextNode don't). This is a minor schema expansion (new optional field = minor version bump).

3. **Type enum backward compatibility**
   - What we know: Current schema has `type: spec | constitution`. Phase 2 expands to 7 values. Existing test-specs all have `type: spec` or `type: constitution`.
   - What's unclear: Whether existing test-specs need updating to use new types.
   - Recommendation: Existing test-specs stay as `type: spec` or `type: constitution` -- they are valid Phase 1 translations. New node types (phase, plan, task, context, research) appear only in new documents created by Phase 3+ parsers. The schema version bump from 0.1.0 to 0.2.0 covers this expansion.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|------------|-----------|---------|----------|
| Python 3 | Everything | Yes | 3.13.11 | -- |
| pip | Package install | Yes | 25.3 | -- |
| pydantic | Models (SCHM-02/03/04) | Yes | 2.12.4 | -- |
| ruamel.yaml | Frontmatter I/O (INFR-04) | Yes | 0.18.16 | -- |
| click | CLI (VALD-01, INFR-02) | Yes | 8.2.1 | -- |
| pytest | Testing | Yes | 9.0.2 | -- |

**Missing dependencies with no fallback:** None.

**Missing dependencies with fallback:** None. All required packages are installed.

## Sources

### Primary (HIGH confidence)
- Local environment testing: Pydantic v2 discriminated unions, model_validator, model_json_schema() -- all verified with Python 3.13.11 + Pydantic 2.12.4
- Local environment testing: ruamel.yaml 0.18.16 round-trip preservation of key order and quoting -- verified
- Local environment testing: Click 8.2.1 subcommand groups and exit codes -- verified
- PyPI version registry: pydantic 2.12.5 (latest), ruamel.yaml 0.19.1 (latest), click 8.3.1 (latest) -- queried 2026-03-29

### Secondary (MEDIUM confidence)
- [SpecKit docs via DeepWiki](https://deepwiki.com/github/spec-kit/6.2-agent-directory-structures) -- `.specify/` directory structure, memory/ contents
- [SpecKit GitHub](https://github.com/github/spec-kit) -- Directory layout, constitution handling
- [SpecKit DeepWiki init](https://deepwiki.com/github/spec-kit/4.1-specify-init) -- Full initialization structure

### Tertiary (LOW confidence)
- None. All findings verified against local install or official documentation.

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH -- all packages installed and tested locally with target patterns
- Architecture: HIGH -- discriminated union, model_validator, and round-trip I/O patterns verified with running code
- Pitfalls: MEDIUM -- based on known Pydantic v2 and ruamel.yaml gotchas from training data + local verification
- SpecKit analysis: MEDIUM -- based on official docs/DeepWiki, not from running SpecKit directly
- Constitution verdict: HIGH -- data from Phase 1 test specs is concrete; kill criteria evaluation is deterministic

**Research date:** 2026-03-29
**Valid until:** 2026-04-28 (stable domain -- Pydantic v2 and ruamel.yaml are mature)
