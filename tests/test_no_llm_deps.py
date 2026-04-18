"""Guard tests: no LLM client libraries in ironspec core, version exists."""

from __future__ import annotations

import re
from pathlib import Path


def test_no_llm_imports():
    """Scan all .py files in ironspec package for LLM client library imports."""
    forbidden_packages = {"openai", "anthropic", "langchain", "llama_index"}
    src_dir = Path(__file__).resolve().parent.parent / "src" / "ironspec"
    violations = []

    for py_file in src_dir.rglob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        for line_num, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            # Skip comments
            if stripped.startswith("#"):
                continue
            for pkg in forbidden_packages:
                # Match: import openai, from openai import ..., from openai.xxx import ...
                if re.search(rf"\bimport\s+{pkg}\b", stripped) or re.search(
                    rf"\bfrom\s+{pkg}\b", stripped
                ):
                    rel = py_file.relative_to(src_dir)
                    violations.append(f"{rel}:{line_num}: {stripped}")

    assert violations == [], (
        f"LLM client library imports found in ironspec core:\n"
        + "\n".join(violations)
    )


def test_version_exists():
    """ironspec.__version__ must be a semver-like string."""
    import ironspec

    assert hasattr(ironspec, "__version__")
    assert isinstance(ironspec.__version__, str)
    assert re.match(r"^\d+\.\d+\.\d+", ironspec.__version__), (
        f"Version {ironspec.__version__!r} does not match semver pattern"
    )
