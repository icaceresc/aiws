"""Regression checks for canonical Skill membership in both plugin packages."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_openai_plugin
import build_claude_plugin
from verify_plugin_packages import verify_skill_parity


class SkillParityTest(unittest.TestCase):
    def test_both_builders_reject_crlf_text(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "example"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_bytes(b"skill\r\n")
            (root / "assets").mkdir()
            logo = root / "assets" / "logo.png"
            logo.write_bytes(b"binary\r\n")
            (root / "distribution" / "claude").mkdir(parents=True)
            (root / "distribution" / "claude" / "README.md").write_bytes(b"readme\n")
            with patch.object(build_openai_plugin, "ROOT", root), \
                    patch.object(build_openai_plugin, "LOGO_SOURCE", logo), \
                    patch.object(build_openai_plugin, "SKILL_NAMES", ("example",)):
                with self.assertRaises(SystemExit):
                    build_openai_plugin.source_files()
            with patch.object(build_claude_plugin, "ROOT", root), \
                    patch.object(build_claude_plugin, "SKILLS", ("example",)):
                with self.assertRaisesRegex(ValueError, "CRLF"):
                    build_claude_plugin.source_files()
                # PNG bytes are binary and must stay accepted.
                (skill / "SKILL.md").write_bytes(b"skill\n")
                self.assertEqual(len(build_claude_plugin.source_files()), 3)

    def test_both_builders_reject_forbidden_reference_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "example"
            (skill / "references" / "SeCrEtS").mkdir(parents=True)
            (skill / "SKILL.md").write_text("skill", encoding="utf-8")
            (skill / "references" / "SeCrEtS" / "note.md").write_text("test", encoding="utf-8")
            (root / "assets").mkdir()
            logo = root / "assets" / "logo.png"
            logo.write_bytes(b"logo")
            (root / "distribution" / "claude").mkdir(parents=True)
            (root / "distribution" / "claude" / "README.md").write_text("readme", encoding="utf-8")
            with patch.object(build_openai_plugin, "ROOT", root), \
                    patch.object(build_openai_plugin, "LOGO_SOURCE", logo), \
                    patch.object(build_openai_plugin, "SKILL_NAMES", ("example",)):
                with self.assertRaises(SystemExit):
                    build_openai_plugin.source_files()
            with patch.object(build_claude_plugin, "ROOT", root), \
                    patch.object(build_claude_plugin, "SKILLS", ("example",)):
                with self.assertRaisesRegex(ValueError, "Out-of-scope package input"):
                    build_claude_plugin.source_files()

    def test_both_builders_allow_absent_references_but_reject_a_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "example"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("skill", encoding="utf-8")
            (root / "assets").mkdir()
            logo = root / "assets" / "logo.png"
            logo.write_bytes(b"logo")
            (root / "distribution" / "claude").mkdir(parents=True)
            (root / "distribution" / "claude" / "README.md").write_text("readme", encoding="utf-8")
            with patch.object(build_claude_plugin, "ROOT", root), \
                    patch.object(build_claude_plugin, "SKILLS", ("example",)), \
                    patch.object(build_openai_plugin, "ROOT", root), \
                    patch.object(build_openai_plugin, "LOGO_SOURCE", logo), \
                    patch.object(build_openai_plugin, "SKILL_NAMES", ("example",)):
                self.assertEqual(len(build_claude_plugin.source_files()), 3)
                self.assertEqual(len(build_openai_plugin.source_files()), 2)
                (skill / "references").write_text("not a directory", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "references directory must be a real directory"):
                    build_claude_plugin.source_files()
                with self.assertRaises(SystemExit):
                    build_openai_plugin.source_files()

    def test_claude_builder_rejects_unallowlisted_skill_support_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            skill = root / "skills" / "example"
            (skill / "references").mkdir(parents=True)
            (skill / "SKILL.md").write_text("skill", encoding="utf-8")
            (skill / "extra.txt").write_text("support", encoding="utf-8")
            (root / "assets").mkdir()
            (root / "assets" / "logo.png").write_bytes(b"logo")
            (root / "distribution" / "claude").mkdir(parents=True)
            (root / "distribution" / "claude" / "README.md").write_text("readme", encoding="utf-8")
            with patch.object(build_claude_plugin, "ROOT", root), \
                    patch.object(build_claude_plugin, "SKILLS", ("example",)):
                with self.assertRaisesRegex(ValueError, "unsupported Skill input outside references"):
                    build_claude_plugin.source_files()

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
