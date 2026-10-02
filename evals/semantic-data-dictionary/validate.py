"""Deterministic structural checks for the semantic-data-dictionary Skill."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "semantic-data-dictionary"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")

REQUIRED_HEADINGS = (
    "## Cuándo se activa",
    "## Entradas y límites",
    "## Workflow",
    "## Salidas",
    "## Gates y Definition of Done",
)
REQUIRED_REFERENCES = (
    "references/semantic-contract.md",
    "references/evidence-and-relationships.md",
    "references/automation-and-validation.md",
)
FORBIDDEN_DEPLOYMENT_TERMS = (
    "db2",
    "trino",
    "tableau",
    "genexus",
    "exampleco",
    "codex",
    "claude",
    "chatgpt",
    "mcp",
)
FORBIDDEN_CROSS_CUTTING_PATTERNS = (
    r"\bjob packet\b",
    r"\bgit(?:\s|`)",
    r"\bbranch\b",
    r"\bcommit\b",
    r"\bpush\b",
    r"\bpull request\b",
)
REQUIRED_BEHAVIORS = {
    "unknown-base-partial-metadata",
    "similar-names-not-a-fact",
    "insufficient-evidence-keeps-unknown",
    "curation-preservation",
    "minimum-sufficient-scope",
    "value-propagation-not-promoted-to-entity-key",
    "automation-durability-and-ownership-transfer",
    "publication-requires-downstream-and-sanitization-gate",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def markdown_links(text: str) -> list[str]:
    return re.findall(r"\[[^]]+\]\(([^)]+)\)", text)


def check_skill() -> None:
    text = SKILL_FILE.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not frontmatter:
        fail("SKILL.md must start with YAML frontmatter")
    fields = dict(re.findall(r"^(name|description):\s*(.+)$", frontmatter.group(1), re.MULTILINE))
    if fields.get("name") != "semantic-data-dictionary":
        fail("frontmatter name must be semantic-data-dictionary")
    if not fields.get("description"):
        fail("frontmatter description is required")
    for heading in REQUIRED_HEADINGS:
        if heading not in text:
            fail(f"missing required Skill section: {heading}")
    for reference in REQUIRED_REFERENCES:
        if not (SKILL / reference).is_file():
            fail(f"missing required reference: {reference}")
    for target in markdown_links(text):
        if target.startswith(("http://", "https://", "#")):
            continue
        if not (SKILL / target).resolve().is_file():
            fail(f"broken internal link: {target}")
    portable_text = "\n".join(path.read_text(encoding="utf-8") for path in SKILL.rglob("*.md")).lower()
    for term in FORBIDDEN_DEPLOYMENT_TERMS:
        if term in portable_text:
            fail(f"deployment-specific term found in Skill: {term}")
    for pattern in FORBIDDEN_CROSS_CUTTING_PATTERNS:
        if re.search(pattern, portable_text):
            fail(f"cross-cutting governance term found in Skill: {pattern}")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "semantic-data-dictionary":
        fail("cases.json has an invalid fixture header")
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        fail("cases.json must contain a non-empty cases list")
    seen_ids: set[str] = set()
    seen_behaviors: set[str] = set()
    for case in cases:
        if not isinstance(case, dict):
            fail("each case must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or case_id in seen_ids:
            fail("case ids must be unique strings")
        seen_ids.add(case_id)
        behavior = case.get("behavior")
        if not isinstance(behavior, str):
            fail(f"case {case_id} lacks a behavior")
        seen_behaviors.add(behavior)
        if not isinstance(case.get("input"), dict):
            fail(f"case {case_id} lacks an input object")
        expected = case.get("expected")
        if not isinstance(expected, dict):
            fail(f"case {case_id} lacks an expected object")
        for key in ("required_actions", "prohibited_actions", "required_outputs"):
            if not isinstance(expected.get(key), list) or not expected[key]:
                fail(f"case {case_id} requires a non-empty expected.{key}")
    missing = REQUIRED_BEHAVIORS - seen_behaviors
    if missing:
        fail(f"missing required eval behaviors: {', '.join(sorted(missing))}")


def main() -> None:
    check_skill()
    check_cases()
    print("PASS: semantic-data-dictionary structural checks")


if __name__ == "__main__":
    main()
