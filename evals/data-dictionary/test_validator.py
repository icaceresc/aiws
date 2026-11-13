"""Mutation checks for the structural validator, not model behavior."""
import contextlib
import importlib.util
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('dictionary_validator', HERE / 'validate.py')
validator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(validator)


class ValidatorMutations(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.skill = self.root / 'data-dictionary'
        shutil.copytree(validator.SKILL, self.skill)
        self.cases = self.root / 'cases.json'
        shutil.copyfile(validator.CASES_FILE, self.cases)
        self.old = validator.SKILL, validator.SKILL_FILE, validator.CASES_FILE
        self.addCleanup(self.restore)
        validator.SKILL, validator.SKILL_FILE, validator.CASES_FILE = self.skill, self.skill / 'SKILL.md', self.cases

    def restore(self):
        validator.SKILL, validator.SKILL_FILE, validator.CASES_FILE = self.old

    def rejected(self, fn):
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(SystemExit) as result:
            fn()
        self.assertNotEqual(result.exception.code, 0)

    def replace(self, path, old, new):
        file = self.skill / path
        text = file.read_text(encoding='utf-8')
        self.assertIn(old, text)
        file.write_bytes(text.replace(old, new, 1).encode('utf-8'))

    def test_remove_source_bronze_guard(self):
        self.replace('SKILL.md', 'A source database is not automatically persisted Bronze.', '')
        self.rejected(validator.check_skill)

    def test_invert_source_bronze_guard(self):
        self.replace('SKILL.md', 'A source database is not automatically persisted Bronze.', 'A source database is always persisted Bronze.')
        self.rejected(validator.check_skill)

    def test_remove_minimum_product(self):
        self.replace('SKILL.md', 'Build a Markdown `README.md` index linking to one page per object.', '')
        self.rejected(validator.check_skill)

    def test_invert_name_guard(self):
        self.replace('SKILL.md', validator.GUARDS['SKILL.md'][0], 'Names alone establish semantics and lineage.')
        self.rejected(validator.check_skill)

    def test_invert_lineage_guard(self):
        self.replace('SKILL.md', next(c for c in validator.GUARDS['SKILL.md'] if c.startswith('Publish a lineage edge')), 'Publish lineage edges without evidence.')
        self.rejected(validator.check_skill)

    def test_empty_reference(self):
        (self.skill / 'references/evidence-and-relationships.md').write_bytes(b'')
        self.rejected(validator.check_skill)

    def test_reference_link(self):
        p = self.skill / 'references/semantic-contract.md'
        p.write_bytes(p.read_bytes() + b'\n[missing](absent.md)\n')
        self.rejected(validator.check_skill)

    def test_placeholder_expectations(self):
        data = json.loads(self.cases.read_text(encoding='utf-8'))
        data['cases'][0]['expected']['required_actions'] = ['x']
        self.cases.write_text(json.dumps(data), encoding='utf-8')
        self.rejected(validator.check_cases)

    def test_missing_behavior(self):
        data = json.loads(self.cases.read_text(encoding='utf-8'))
        data['cases'] = [c for c in data['cases'] if c['behavior'] != 'lineage-not-a-join']
        self.cases.write_text(json.dumps(data), encoding='utf-8')
        self.rejected(validator.check_cases)

    def test_every_guard_deletion_is_rejected(self):
        for name, clauses in validator.GUARDS.items():
            for clause in clauses:
                with self.subTest(file=name, clause=clause):
                    file = self.skill / name
                    original = file.read_bytes()
                    try:
                        self.replace(name, clause, '')
                        self.rejected(validator.check_skill)
                    finally:
                        file.write_bytes(original)

    def test_known_contradictions_appended_are_rejected(self):
        for claim in ('A source database is always persisted Bronze.',
                      'Names alone establish semantics.',
                      'Publish lineage edges without evidence.'):
            with self.subTest(claim=claim):
                file = self.skill / 'SKILL.md'
                original = file.read_bytes()
                try:
                    file.write_bytes(original + ('\n' + claim + '\n').encode('utf-8'))
                    self.rejected(validator.check_skill)
                finally:
                    file.write_bytes(original)

    def test_unmodified_candidate(self):
        validator.check_skill()
        validator.check_cases()


if __name__ == '__main__':
    unittest.main()
