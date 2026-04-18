"""Tests for IronSpec frontmatter I/O (read_frontmatter, write_frontmatter, round-trip)."""

from __future__ import annotations

from pathlib import Path

import pytest

from ironspec.io.frontmatter import _to_plain, read_frontmatter, write_frontmatter


# ---------------------------------------------------------------------------
# TestReadFrontmatter
# ---------------------------------------------------------------------------


class TestReadFrontmatter:
    def test_returns_dict_and_body(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("---\ntitle: Hello\n---\nBody text.\n", encoding="utf-8")
        meta, body = read_frontmatter(f)
        assert isinstance(meta, dict)
        assert meta["title"] == "Hello"
        assert "Body text." in body

    def test_returns_empty_dict_for_no_frontmatter(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("Just plain text, no frontmatter.\n", encoding="utf-8")
        meta, body = read_frontmatter(f)
        assert meta == {}
        assert "Just plain text" in body

    def test_handles_empty_frontmatter(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("---\n---\nBody after empty frontmatter.\n", encoding="utf-8")
        meta, body = read_frontmatter(f)
        assert meta == {}
        assert "Body after empty frontmatter." in body

    def test_handles_empty_body(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("---\nkey: value\n---\n", encoding="utf-8")
        meta, body = read_frontmatter(f)
        assert meta == {"key": "value"}
        assert body == ""

    def test_converts_to_plain_dict(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("---\nnested:\n  a: 1\n  b: 2\n---\n", encoding="utf-8")
        meta, _ = read_frontmatter(f)
        # Should be a plain dict, not ruamel CommentedMap
        assert type(meta) is dict
        assert type(meta["nested"]) is dict

    def test_preserves_list_values(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("---\nitems:\n  - alpha\n  - beta\n  - gamma\n---\n", encoding="utf-8")
        meta, _ = read_frontmatter(f)
        assert meta["items"] == ["alpha", "beta", "gamma"]
        assert type(meta["items"]) is list

    def test_preserves_nested_dict_values(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text(
            "---\nouter:\n  inner:\n    deep: value\n---\n", encoding="utf-8"
        )
        meta, _ = read_frontmatter(f)
        assert meta["outer"]["inner"]["deep"] == "value"

    def test_preserves_boolean_values(self, tmp_path: Path):
        f = tmp_path / "test.md"
        f.write_text("---\nenabled: true\ndisabled: false\n---\n", encoding="utf-8")
        meta, _ = read_frontmatter(f)
        assert meta["enabled"] is True
        assert meta["disabled"] is False


# ---------------------------------------------------------------------------
# TestWriteFrontmatter
# ---------------------------------------------------------------------------


class TestWriteFrontmatter:
    def test_creates_file_with_delimiters(self, tmp_path: Path):
        f = tmp_path / "output.md"
        write_frontmatter(f, {"title": "Test"}, "Body content.\n")
        text = f.read_text(encoding="utf-8")
        assert text.startswith("---\n")
        assert "\n---\n" in text
        assert "Body content." in text

    def test_creates_parent_directories(self, tmp_path: Path):
        f = tmp_path / "sub" / "dir" / "deep" / "output.md"
        assert not f.parent.exists()
        write_frontmatter(f, {"key": "val"}, "Content.\n")
        assert f.exists()
        meta, body = read_frontmatter(f)
        assert meta["key"] == "val"


# ---------------------------------------------------------------------------
# TestFrontmatterRoundTrip
# ---------------------------------------------------------------------------


class TestFrontmatterRoundTrip:
    def test_basic_round_trip(self, tmp_path: Path):
        f = tmp_path / "roundtrip.md"
        original_meta = {"title": "Round Trip", "version": "1.0", "tags": ["a", "b"]}
        original_body = "This is the body.\n"
        write_frontmatter(f, original_meta, original_body)
        meta, body = read_frontmatter(f)
        assert meta == original_meta
        assert body == original_body

    def test_preserves_special_characters(self, tmp_path: Path):
        f = tmp_path / "special.md"
        original_meta = {
            "description": "Contains: colons and 'quotes' and \"double quotes\"",
            "path": "/some/path/to/file.py",
        }
        original_body = "Body with special: chars.\n"
        write_frontmatter(f, original_meta, original_body)
        meta, body = read_frontmatter(f)
        assert meta["description"] == original_meta["description"]
        assert meta["path"] == original_meta["path"]

    def test_preserves_multiline_body(self, tmp_path: Path):
        f = tmp_path / "multiline.md"
        original_body = "Line one.\n\nLine three after blank.\n\n## Heading\n\nMore content.\n"
        write_frontmatter(f, {"title": "ML"}, original_body)
        meta, body = read_frontmatter(f)
        assert body == original_body

    def test_preserves_numeric_values(self, tmp_path: Path):
        f = tmp_path / "numeric.md"
        original_meta = {"count": 42, "ratio": 3.14, "zero": 0}
        write_frontmatter(f, original_meta, "")
        meta, _ = read_frontmatter(f)
        assert meta["count"] == 42
        assert meta["ratio"] == 3.14
        assert meta["zero"] == 0

    def test_to_plain_converts_nested_structures(self):
        """Test _to_plain helper directly with nested structures."""
        from ruamel.yaml import YAML
        import io

        yaml = YAML()
        data = yaml.load(io.StringIO("a:\n  b:\n    - 1\n    - 2\n  c: true\n"))
        plain = _to_plain(data)
        assert type(plain) is dict
        assert type(plain["a"]) is dict
        assert type(plain["a"]["b"]) is list
        assert plain["a"]["b"] == [1, 2]
        assert plain["a"]["c"] is True
