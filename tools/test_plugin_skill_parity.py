"""Regression checks for canonical Skill membership in both plugin packages."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_openai_plugin
from verify_plugin_packages import verify_skill_parity


class SkillParityTest(unittest.TestCase):
    def test_openai_builder_rejects_unallowlisted_skill_support_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "example"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text("skill", encoding="utf-8")
            (skill / "extra.txt").write_text("support", encoding="utf-8")
            logo = root / "logo.png"
            logo.write_bytes(b"logo")
            with patch.object(build_openai_plugin, "ROOT", root), \
                    patch.object(build_openai_plugin, "LOGO_SOURCE", logo), \
                    patch.object(build_openai_plugin, "SKILL_NAMES", ("example",)):
                with self.assertRaises(SystemExit):
                    build_openai_plugin.source_files()

    def test_missing_and_extra_skill_files_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source"
            openai = root / "openai"
            claude = root / "claude"
            for base in (source, openai, claude):
                skill = base / "skills" / "example"
                skill.mkdir(parents=True)
                (skill / "SKILL.md").write_text("skill", encoding="utf-8")
                (skill / "extra.txt").write_text("support", encoding="utf-8")
            verify_skill_parity(source, (openai, claude), ("example",))
            (openai / "skills" / "example" / "extra.txt").unlink()
            with self.assertRaises(AssertionError):
                verify_skill_parity(source, (openai, claude), ("example",))
            (openai / "skills" / "example" / "extra.txt").write_text("support", encoding="utf-8")
            (claude / "skills" / "example" / "unexpected.txt").write_text("extra", encoding="utf-8")
            with self.assertRaises(AssertionError):
                verify_skill_parity(source, (openai, claude), ("example",))
            (claude / "skills" / "example" / "unexpected.txt").unlink()
            (claude / "skills" / "example" / "extra.txt").write_text("different", encoding="utf-8")
            with self.assertRaises(AssertionError):
                verify_skill_parity(source, (openai, claude), ("example",))


if __name__ == "__main__":
    unittest.main()
