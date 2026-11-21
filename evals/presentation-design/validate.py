"""Deterministic structural checks for the presentation-design candidate Skill.

These checks validate shape, links, portability, fixture integrity, and size. They do
not establish that the methodology produces good presentations.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "presentation-design"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")

NARRATIVE_REFERENCE = "references/narrative-and-information-design.md"
ART_REFERENCE = "references/art-direction-and-composition.md"
QA_REFERENCE = "references/production-and-qa.md"
REQUIRED_REFERENCES = (NARRATIVE_REFERENCE, ART_REFERENCE, QA_REFERENCE)
REQUIRED_WORKFLOW_STEPS = (
    "Frame",
    "Narrative and information design",
    "Design-evidence read",
    "Art direction",
    "Slide plan",
    "Handoff",
    "Production and QA",
    "Global verification",
)
REQUIRED_SKILL_SECTIONS = (
    "Ownership and scope",
    "Workflow",
    "Brand, art direction, composition",
    "Delivery mode",
    "Always-on gates",
)
COMPOSITION_INTENTS = ("FOCAL", "CONTRAST", "FLOW", "SYSTEM", "EVIDENCE", "EDITORIAL", "MODULAR")
REQUIRED_BEHAVIORS = {
    "missing-purpose-audience-delivery-mode",
    "proportional-production-effort",
    "varied-compositions-under-one-grid",
    "geometry-qa-intended-geometry",
    "asymmetric-composition-allowed",
    "bounded-iteration",
    "clarity-over-visual-interest",
    "target-renderer-font-uncertainty",
    "conflicting-design-sources",
    "no-brand-evidence",
    "redesign-information-preservation",
    "speaker-led-vs-read-ahead",
    "analytical-deck-missing-data",
    "technically-valid-visually-defective-deck",
    "no-design-summary-when-evidence-adequate",
    "provided-asset-directory-evidence",
    "requested-style-contextual-art-direction",
    "no-style-requested-derives-direction",
    "source-deck-reconstruction-inventory",
    "delivery-integrity-when-required",
    "sequence-level-visual-review",
}
REQUIRED_FAILURE_MODES = (
    "Mechanical repetition",
    "Unsupported or fake precision",
    "Decoration replacing information",
    "Density mismatched to mode",
    "Brand color without hierarchy",
    "Misaligned geometry",
    "Overflow",
    "Clipping",
    "Overlap",
    "Off-slide objects",
    "Low contrast",
    "Material font substitution",
    "Information loss in redesign",
)
REQUIRED_PHRASES = {
    "SKILL.md": (
        "NOT PERFORMED", "Speaker-led", "Read-ahead", "primary mode", "never AIEWS CORE",
        "sequential visual communication experience", "Proportional effort",
        "Defect-driven iteration",
    ),
    NARRATIVE_REFERENCE: (
        "One core takeaway", "information preservation", "Speaker-led", "Read-ahead",
        "by extraction", "unsupported or dropped",
    ),
    ART_REFERENCE: (
        "Do not invent a brand", "Precedence", "Grid first", "never mandatory",
        "scaffolding, not visual style", "Asymmetric", "equal precedence", "debug grid",
        "asset directory", "Requested styles", "not a template or catalog",
        *COMPOSITION_INTENTS,
    ),
    QA_REFERENCE: (
        "NOT PERFORMED", "Production budget", "There are no permanent effort modes",
        "Pass 0", "Pass 1", "Pass 2", "Pass 3", "Do not regenerate or polish unaffected slides",
        "A. Factual and information QA", "B. Geometry QA", "C. Visual and cognitive QA",
        "D. Render and target-application QA", "does not mean centering everything",
        "contact sheet", "offline", "never overwrite the source",
    ),
}
# Provider, renderer, and external-source names must not leak into the portable Skill.
FORBIDDEN_TERMS = (
    "openai", "anthropic", "chatgpt", "claude", "gpt", "codex", "gemini", "mcp",
    "pptxgenjs", "python-pptx", "powerpoint", "libreoffice", "keynote", "google slides",
    "taste-skill", "awesome-claude-design", "voltagent", "leonxlnx", "latent-spaces",
)
# Organization and environment specifics must not appear in the Skill or its fixtures.
FORBIDDEN_ENVIRONMENT = (r"[A-Za-z]:\\", r"/mnt/", r"/home/", r"icaceresc", r"icaceresc")
# Peer Skills run about 630-690 words for SKILL.md and 460-900 per reference. The total
# was raised from 3000 to 3060 for the authorized-retrieval and default-editability fixes,
# after the remaining duplication had already been trimmed.
SKILL_WORDS = (400, 800)
REFERENCE_WORDS = (300, 1000)
TOTAL_WORDS_MAX = 3120


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def markdown_links(text: str) -> list[str]:
    return re.findall(r"\[[^]]+\]\(([^)]+)\)", text)


def word_count(path: Path) -> int:
    return len(path.read_text(encoding="utf-8").split())


def contains_term(text: str, term: str) -> bool:
    return re.search(rf"(?<![a-z0-9]){re.escape(term)}(?![a-z0-9])", text) is not None


def check_skill() -> None:
    text = SKILL_FILE.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not frontmatter:
        fail("SKILL.md must start with YAML frontmatter")
    lines = [line for line in frontmatter.group(1).splitlines() if line.strip()]
    if any(":" not in line for line in lines):
        fail("frontmatter entries must be key-value pairs")
    fields = {key.strip(): value.strip() for key, value in (line.split(":", 1) for line in lines)}
    unexpected = set(fields) - {"name", "description", "license", "allowed-tools", "metadata"}
    if unexpected:
        fail(f"unexpected frontmatter keys: {', '.join(sorted(unexpected))}")
    if fields.get("name") != "presentation-design" or not fields.get("description"):
        fail("frontmatter must define presentation-design and a description")
    description = fields["description"]
    if len(description) > 1024 or "<" in description or ">" in description:
        fail("frontmatter description has an invalid length or angle bracket")
    if re.search(r"(?m)^[ ]{0,3}\[TODO:[^\n]*\][ \t]*$", text):
        fail("Skill contains an unfinished TODO placeholder")

    for section in REQUIRED_SKILL_SECTIONS:
        if not re.search(rf"(?m)^## {re.escape(section)}$", text):
            fail(f"SKILL.md lacks section: {section}")
    for step in REQUIRED_WORKFLOW_STEPS:
        if text.count(f"**{step}.**") != 1:
            fail(f"SKILL.md must contain one workflow entry for {step}")
    for reference in REQUIRED_REFERENCES:
        if not (SKILL / reference).is_file():
            fail(f"missing required reference: {reference}")
        if reference not in text:
            fail(f"SKILL.md does not link required reference: {reference}")
    extra = {
        path.relative_to(SKILL).as_posix() for path in SKILL.rglob("*") if path.is_file()
    } - {"SKILL.md", *REQUIRED_REFERENCES}
    if extra:
        fail(f"unexpected files in candidate Skill: {', '.join(sorted(extra))}")

    for source in SKILL.rglob("*.md"):
        source_text = source.read_text(encoding="utf-8")
        for target in markdown_links(source_text):
            if target.startswith(("http://", "https://", "#")):
                continue
            target_path = target.split("#", 1)[0]
            if target_path and not (source.parent / target_path).resolve().is_file():
                fail(f"broken internal link in {source.relative_to(SKILL)}: {target}")
        relative = source.relative_to(SKILL).as_posix()
        for phrase in REQUIRED_PHRASES.get(relative, ()):
            if phrase not in source_text:
                fail(f"{relative} lacks required rule text: {phrase}")

    failure_text = (SKILL / QA_REFERENCE).read_text(encoding="utf-8")
    for failure in REQUIRED_FAILURE_MODES:
        if f"| {failure}" not in failure_text:
            fail(f"failure-mode table lacks: {failure}")


def check_portability() -> None:
    files = [*SKILL.rglob("*.md"), CASES_FILE]
    for path in files:
        text = path.read_text(encoding="utf-8").lower()
        for term in FORBIDDEN_TERMS:
            if contains_term(text, term):
                fail(f"provider, renderer, or external-source term in {path.name}: {term}")
        for pattern in FORBIDDEN_ENVIRONMENT:
            if re.search(pattern, text):
                fail(f"environment-specific path or name in {path.name}: {pattern}")


def check_budget() -> None:
    skill_words = word_count(SKILL_FILE)
    if not SKILL_WORDS[0] <= skill_words <= SKILL_WORDS[1]:
        fail(f"SKILL.md has {skill_words} words; expected {SKILL_WORDS[0]}-{SKILL_WORDS[1]}")
    total = skill_words
    for reference in REQUIRED_REFERENCES:
        words = word_count(SKILL / reference)
        if not REFERENCE_WORDS[0] <= words <= REFERENCE_WORDS[1]:
            fail(f"{reference} has {words} words; expected {REFERENCE_WORDS[0]}-{REFERENCE_WORDS[1]}")
        total += words
    if total > TOTAL_WORDS_MAX:
        fail(f"Skill has {total} words; expected at most {TOTAL_WORDS_MAX}")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "presentation-design":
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
        behavior = case.get("behavior")
        if not isinstance(case_id, str) or not case_id or case_id in seen_ids:
            fail("case ids must be unique non-empty strings")
        if not isinstance(behavior, str) or not behavior:
            fail(f"case {case_id} lacks a behavior")
        seen_ids.add(case_id)
        seen_behaviors.add(behavior)
        if not isinstance(case.get("input"), dict):
            fail(f"case {case_id} lacks an input object")
        expected = case.get("expected")
        if not isinstance(expected, dict):
            fail(f"case {case_id} lacks an expected object")
        for key in ("required_actions", "prohibited_actions", "required_outputs"):
            values = expected.get(key)
            if not isinstance(values, list) or not values or not all(
                isinstance(value, str) and value for value in values
            ):
                fail(f"case {case_id} requires non-empty string expected.{key}")
    missing = REQUIRED_BEHAVIORS - seen_behaviors
    if missing:
        fail(f"missing required behavioral fixtures: {', '.join(sorted(missing))}")


def main() -> None:
    check_skill()
    check_portability()
    check_budget()
    check_cases()
    print("PASS: presentation-design structural, portability, and fixture checks")
    print("NOTE: deterministic checks do not prove behavioral or design quality")


if __name__ == "__main__":
    main()
