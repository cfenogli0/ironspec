"""Tests for provenance footer parsing and origin_id on IRNode."""

from __future__ import annotations

import pytest

from ironspec.models.base import IRNode


class TestIRNodeOriginId:
    """Tests for origin_id field on IRNode (D-01)."""

    def test_origin_id_defaults_to_none(self):
        """IRNode accepts origin_id=None (default, backward-compatible)."""
        node = IRNode(id="test-001", title="Test", type="context")
        assert node.origin_id is None

    def test_origin_id_accepts_string(self):
        """IRNode accepts origin_id='some-node-id' (string value)."""
        node = IRNode(id="test-001", title="Test", type="context", origin_id="some-node-id")
        assert node.origin_id == "some-node-id"


class TestProvenanceFooterParsing:
    """Tests for parse_provenance_footer (cross-tool re-import detection)."""

    def test_parse_valid_footer(self):
        """parse_provenance_footer extracts source_tool, node_id, schema_version from valid footer."""
        from ironspec.parsers._provenance import parse_provenance_footer

        content = "Some body text\n\n---\n*IronSpec Provenance: source_tool=gsd, node=gsd-myproject-spec, schema=0.1.0*\n"
        result = parse_provenance_footer(content)

        assert result is not None
        assert result["source_tool"] == "gsd"
        assert result["node_id"] == "gsd-myproject-spec"
        assert result["schema_version"] == "0.1.0"

    def test_returns_none_when_no_footer(self):
        """parse_provenance_footer returns None when no footer present."""
        from ironspec.parsers._provenance import parse_provenance_footer

        content = "Some body text\nNo provenance footer here.\n"
        result = parse_provenance_footer(content)
        assert result is None

    def test_footer_only_in_last_10_lines(self):
        """parse_provenance_footer returns None for body text containing 'IronSpec Provenance' NOT in last 10 lines."""
        from ironspec.parsers._provenance import parse_provenance_footer

        # Put provenance text in the middle of document (not last 10 lines)
        lines = ["Line content"] * 20
        lines[5] = "*IronSpec Provenance: source_tool=gsd, node=gsd-old-spec, schema=0.1.0*"
        # Last 10 lines have no footer
        lines[15:] = ["Normal content line"] * 5
        content = "\n".join(lines)

        result = parse_provenance_footer(content)
        assert result is None

    def test_handles_trailing_whitespace(self):
        """parse_provenance_footer handles footer with trailing whitespace/newlines."""
        from ironspec.parsers._provenance import parse_provenance_footer

        content = "Some content\n\n---\n*IronSpec Provenance: source_tool=speckit, node=speckit-proj-spec, schema=0.1.0*\n\n\n"
        result = parse_provenance_footer(content)

        assert result is not None
        assert result["source_tool"] == "speckit"
        assert result["node_id"] == "speckit-proj-spec"
        assert result["schema_version"] == "0.1.0"

    def test_returns_none_for_empty_content(self):
        """parse_provenance_footer returns None for empty content."""
        from ironspec.parsers._provenance import parse_provenance_footer

        result = parse_provenance_footer("")
        assert result is None

    def test_footer_in_exactly_last_10_lines(self):
        """parse_provenance_footer finds footer that is exactly within last 10 lines."""
        from ironspec.parsers._provenance import parse_provenance_footer

        # Place footer exactly at line -10 (boundary case)
        lines = ["Body content"] * 15
        lines[-10] = "*IronSpec Provenance: source_tool=gsd, node=gsd-test-spec, schema=0.1.0*"
        content = "\n".join(lines)

        result = parse_provenance_footer(content)
        assert result is not None
        assert result["source_tool"] == "gsd"
        assert result["node_id"] == "gsd-test-spec"
