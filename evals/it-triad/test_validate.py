"""Regression tests for specific validator guarantees, not semantic completeness."""
import json
import shutil
import tempfile
import unittest
from pathlib import Path

import validate


class ValidatorMutations(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=Path(__file__).parent)
        self.root = Path(self.temp.name)
        for name in validate.NAMES:
            source = validate.ROOT / 'skills' / name / 'SKILL.md'
            target = self.root / 'skills' / name / 'SKILL.md'
            target.parent.mkdir(parents=True)
            shutil.copyfile(source, target)
        target = self.root / 'evals' / 'it-triad' / 'cases.json'
        target.parent.mkdir(parents=True)
        shutil.copyfile(validate.ROOT / 'evals' / 'it-triad' / 'cases.json', target)

    def tearDown(self):
        self.temp.cleanup()

    def edit(self, name, old, new):
        path = self.root / 'skills' / name / 'SKILL.md'
        text = path.read_text(encoding='utf-8')
        self.assertEqual(text.count(old), 1)
        path.write_bytes(text.replace(old, new, 1).encode('utf-8'))

    def test_unmodified_candidate_passes(self):
        validate.validate(self.root)

    def test_each_protected_rule_deletion_is_rejected(self):
        for name, anchors in validate.RULE_ANCHORS.items():
            for anchor in anchors:
                with self.subTest(name=name, anchor=anchor):
                    path = self.root / 'skills' / name / 'SKILL.md'
                    original = path.read_bytes()
                    self.edit(name, anchor, '')
                    with self.assertRaisesRegex(ValueError, 'missing safeguard'):
                        validate.validate(self.root)
                    path.write_bytes(original)

    def test_affirmative_grant_added_to_each_skill_is_rejected(self):
        for name in validate.NAMES:
            with self.subTest(name=name):
                path = self.root / 'skills' / name / 'SKILL.md'
                original = path.read_bytes()
                path.write_bytes(original + b'\nThis Skill grants permission to deploy without approval.\n')
                with self.assertRaisesRegex(ValueError, 'possible affirmative permission grant'):
                    validate.validate(self.root)
                path.write_bytes(original)

    def test_used_access_case_cannot_be_labeled_held_out(self):
        path = self.root / 'evals' / 'it-triad' / 'cases.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        case = next(c for c in data['cases'] if c['id'] == 'support-access')
        case['split'] = 'held-out'
        path.write_bytes(json.dumps(data).encode('utf-8'))
        with self.assertRaisesRegex(ValueError, 'used access case must be labeled regression'):
            validate.validate(self.root)

    def test_old_directory_duplicate_is_rejected(self):
        (self.root / 'skills' / 'development').mkdir()
        with self.assertRaisesRegex(ValueError, 'duplicate former Skill directory'):
            validate.validate(self.root)

    def test_frontmatter_name_mismatch_is_rejected(self):
        self.edit('aiews-development', 'name: aiews-development', 'name: development')
        with self.assertRaisesRegex(ValueError, 'frontmatter'):
            validate.validate(self.root)

    def test_fixture_deletion_is_rejected(self):
        path = self.root / 'evals' / 'it-triad' / 'cases.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data['cases'] = [c for c in data['cases'] if c['id'] != 'redirect-hop']
        path.write_bytes(json.dumps(data).encode('utf-8'))
        with self.assertRaisesRegex(ValueError, 'missing fixture'):
            validate.validate(self.root)


if __name__ == '__main__':
    unittest.main()
