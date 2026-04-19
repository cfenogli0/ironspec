from __future__ import annotations
from pathlib import Path
from ironspec.io.frontmatter import read_frontmatter

SKILL_PATH = Path(".claude/skills/spec-translate/SKILL.md")


class TestSkillFile:
    def test_skill_file_exists(self) -> None:
        assert SKILL_PATH.exists(), f"Skill file not found at {SKILL_PATH}"

    def test_skill_frontmatter_has_name(self) -> None:
        fm, _ = read_frontmatter(SKILL_PATH)
        assert fm.get("name") == "spec-translate"

    def test_skill_frontmatter_has_allowed_tools(self) -> None:
        fm, _ = read_frontmatter(SKILL_PATH)
        assert "allowed-tools" in fm
        assert "ironspec" in fm["allowed-tools"]

    def test_skill_frontmatter_disables_model_invocation(self) -> None:
        fm, _ = read_frontmatter(SKILL_PATH)
        assert fm.get("disable-model-invocation") is True

    def test_skill_body_contains_translate_command(self) -> None:
        _, body = read_frontmatter(SKILL_PATH)
        assert "ironspec translate" in body

    def test_skill_body_contains_arguments_passthrough(self) -> None:
        _, body = read_frontmatter(SKILL_PATH)
        assert "$ARGUMENTS" in body

    def test_skill_body_contains_error_severity_handling(self) -> None:
        _, body = read_frontmatter(SKILL_PATH)
        assert "ERROR-SEVERITY" in body
