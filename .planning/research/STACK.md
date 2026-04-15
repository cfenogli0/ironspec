# Stack Research — IronSpec

## Core Language

**Python 3.11+** — already decided in constraints. No debate here.

## Schema & Data Modeling

| Library | Version | Role | Rationale | Confidence |
|---------|---------|------|-----------|------------|
| **pydantic** | 2.x | IR document model, validation | Strict mode for schema enforcement, built-in JSON Schema export, fast validation. Replaces raw dataclasses for IR models. Serialization/deserialization built-in. | High |
| **python-frontmatter** | 1.1.x | Frontmatter I/O | De facto standard for YAML frontmatter in markdown files. Handles the split between frontmatter (metadata) and body (content). | High |
| **pyyaml** | 6.x | YAML parsing (underlying) | python-frontmatter uses this under the hood. Pin it explicitly. | High |

**Why pydantic over raw dataclasses:** Dataclasses give you a struct. Pydantic gives you a struct with validation, serialization, JSON Schema export, and strict type coercion. For an IR where "every field must be justified" and validation is a primary feature, pydantic is the right tool. The `model_validator` and `field_validator` decorators handle cross-field validation (e.g., `blocked_by` required when `status == blocked`).

**Why NOT attrs:** attrs is lighter than pydantic but doesn't give you JSON Schema export or built-in serialization. For an IR that needs to be machine-readable and human-readable, pydantic's serialization story wins.

## CLI Framework

| Library | Version | Role | Rationale | Confidence |
|---------|---------|------|-----------|------------|
| **click** | 8.x | CLI interface | Already in constraints. Mature, well-documented, composable command groups. `ironspec validate`, `ironspec translate`, `ironspec emit` as subcommands. | High |

**Why NOT typer:** Typer wraps click and adds type annotation magic. For a CLI this focused, click is simpler and more explicit. Typer adds a dependency for syntactic sugar we don't need.

## Hashing & Checksums

| Library | Version | Role | Rationale | Confidence |
|---------|---------|------|-----------|------------|
| **hashlib** | stdlib | File checksums for drift detection | SHA-256 for raw import node checksums. No external dependency needed. | High |

## Testing

| Library | Version | Role | Rationale | Confidence |
|---------|---------|------|-----------|------------|
| **pytest** | 8.x | Test runner | Standard. Fixtures for test spec directories, parametrize for round-trip matrix. | High |
| **pytest-snapshot** or **syrupy** | latest | Snapshot testing for round-trip fidelity | Round-trip tests compare IR v1 vs IR v2. Snapshot testing captures expected output and diffs against actual. Syrupy is more actively maintained. | Medium |
| **deepdiff** | 7.x | Structural diff for IR documents | `goal` must be identical, `acceptance_criteria` count must match — deepdiff gives you field-level diff with semantic comparison options. | Medium |

## Graph / DAG

**No dedicated graph library for v1.** The DAG is expressed through relationship fields (`depends_on`, `related`, `derived_from`, `supersedes`, `governed_by`) on IR nodes, and wikilinks in Obsidian. The vault IS the graph database — Dataview queries traverse it. Adding networkx or similar would be premature; the relationships are simple enough to validate with pydantic and test with pytest.

**Revisit if:** DAG validation (cycle detection, unreachable nodes) becomes a requirement. networkx would be the right tool then.

## What NOT to Use

| Library | Why Not |
|---------|---------|
| **marshmallow** | Older serialization lib, pydantic supersedes it for new projects |
| **cerberus** | Validation-only, doesn't give you the data model |
| **typer** | Syntactic sugar over click we don't need |
| **networkx** | Premature for v1 DAG needs |
| **SQLite / TinyDB** | The vault is the database. Don't add a second storage layer. |
| **jinja2** | Emitter templates are simple string formatting. Jinja adds complexity for no gain at this scale. |

## Dependencies Summary

```
# pyproject.toml
[project]
requires-python = ">=3.11"
dependencies = [
    "pydantic>=2.0,<3.0",
    "python-frontmatter>=1.1,<2.0",
    "pyyaml>=6.0,<7.0",
    "click>=8.0,<9.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "syrupy>=4.0",
    "deepdiff>=7.0",
    "ruff>=0.4",
]
```

Minimal. Six runtime dependencies (pydantic, frontmatter, pyyaml, click, pathlib stdlib, hashlib stdlib). Four dev dependencies. No LLM calls in core — pure Python.
