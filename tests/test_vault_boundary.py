"""Boundary enforcement tests for vault writer: symlink escape and path traversal."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from ironspec.vault.writer import VaultAccessError, assert_vault_access


class TestVaultBoundaryEnforcement:
    """Tests for assert_vault_access path boundary enforcement (D-15)."""

    def test_valid_path_passes(self, tmp_path: Path) -> None:
        """Path inside specs/ should not raise."""
        vault_path = tmp_path / "vault"
        target = vault_path / "specs" / "myproject" / "node-001.md"
        # Should not raise
        assert_vault_access(target, vault_path)

    def test_traversal_raises(self, tmp_path: Path) -> None:
        """Path with ../traversal must raise VaultAccessError."""
        vault_path = tmp_path / "vault"
        # Construct a path that traverses outside specs/
        target = vault_path / "specs" / ".." / "outside" / "evil.md"
        with pytest.raises(VaultAccessError):
            assert_vault_access(target, vault_path)

    def test_symlink_escape_raises(self, tmp_path: Path) -> None:
        """Symlink from inside specs/ pointing outside vault must raise VaultAccessError."""
        vault_path = tmp_path / "vault"
        outside_dir = tmp_path / "outside"
        outside_dir.mkdir(parents=True)
        specs_dir = vault_path / "specs" / "myproject"
        specs_dir.mkdir(parents=True)

        # Create symlink inside specs/ pointing to outside dir
        link_path = specs_dir / "escape_link"
        link_path.symlink_to(outside_dir)
        target = link_path / "evil.md"

        with pytest.raises(VaultAccessError):
            assert_vault_access(target, vault_path)

    def test_both_paths_resolved(self, tmp_path: Path) -> None:
        """vault_path itself as symlink must be resolved correctly."""
        real_vault = tmp_path / "real_vault"
        real_vault.mkdir(parents=True)
        symlink_vault = tmp_path / "symlink_vault"
        symlink_vault.symlink_to(real_vault)

        # Path inside specs/ of the symlinked vault -- should pass
        target = real_vault / "specs" / "proj" / "node.md"
        assert_vault_access(target, symlink_vault)

    def test_path_exactly_at_specs_passes(self, tmp_path: Path) -> None:
        """Path equal to specs/ root (not inside a project subdir) should pass since it's still inside specs/."""
        vault_path = tmp_path / "vault"
        target = vault_path / "specs" / "some-file.md"
        # This is inside specs/, so it should pass
        assert_vault_access(target, vault_path)

    def test_path_outside_specs_raises(self, tmp_path: Path) -> None:
        """Path directly in vault root (not under specs/) must raise."""
        vault_path = tmp_path / "vault"
        target = vault_path / "not-specs" / "node.md"
        with pytest.raises(VaultAccessError):
            assert_vault_access(target, vault_path)
