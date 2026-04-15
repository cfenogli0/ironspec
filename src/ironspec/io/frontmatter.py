"""Frontmatter I/O using ruamel.yaml for round-trip preservation."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML


_FM_PATTERN = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)", re.DOTALL)

_yaml = YAML()
_yaml.preserve_quotes = True


def read_frontmatter(path: Path) -> tuple[dict[str, Any], str]:
    """Read a file with YAML frontmatter.

    Returns (frontmatter_dict, body_text).
    If no frontmatter found, returns ({}, full_text).
    """
    text = path.read_text(encoding="utf-8")
    match = _FM_PATTERN.match(text)
    if not match:
        return {}, text

    import io

    yaml_str = match.group(1)
    body = match.group(2)

    stream = io.StringIO(yaml_str)
    data = _yaml.load(stream)
    if data is None:
        data = {}

    # Convert CommentedMap/CommentedSeq to plain dict/list
    data = _to_plain(data)

    return data, body


def _to_plain(obj: Any) -> Any:
    """Recursively convert ruamel types to plain Python types."""
    if isinstance(obj, dict):
        return {k: _to_plain(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_to_plain(v) for v in obj]
    return obj


def write_frontmatter(path: Path, metadata: dict[str, Any], body: str) -> None:
    """Write a file with YAML frontmatter + body."""
    import io

    stream = io.StringIO()
    _yaml.dump(metadata, stream)
    yaml_str = stream.getvalue()

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("---\n")
        f.write(yaml_str)
        f.write("---\n")
        if body:
            f.write(body)
