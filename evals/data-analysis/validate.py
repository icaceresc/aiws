"""Deterministic structural checks for the data-analysis Skill.

These checks validate shape, links, portability, fixture integrity, and one toy
denominator case. They do not run an agent and do not prove analytical behavior.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "data-analysis"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")

CONTRACT_REFERENCE = "references/analytical-contract-and-source-model.md"
DECISIONS_REFERENCE = "references/analysis-and-visual-decisions.md"
REQUIRED_SKILL_SECTIONS = (
    "Ownership and routing",
    "Workflow",
    "Minimal decision rules",
    "Acceptance evidence",
)
REQUIRED_WORKFLOW_STEPS = (
    "Question before visualization",
    "Inspect existing assets first",
    "Contract the analytical population",
    "Choose the smallest adequate source model",
    "Put computation where it belongs",
    "Define filter semantics explicitly",
    "Design the explanation",
    "Verify against independent evidence",
    "Handoff and adoption",
)
REQUIRED_REFERENCE_SECTIONS = ("Metric contract", "Source model", "Computation placement", "Filter semantics")
# Topics the candidate bundle required; each must survive in the Skill text.
REQUIRED_TOPICS = ("grain", "denominator", "filter", "reus", "materializ", "approval", "as-of", "privacy")
REQUIRED_PHRASES = {
    "SKILL.md": (
        "AI Work System Orchestrator", "Model Development", "Semantic Data Dictionary",
        "Presentation Design", "not one physical table", "Static or schema checks alone",
    ),
    CONTRACT_REFERENCE: (
        "**meaning and lineage**", "Without that reconciliation", "treat unknown outcome rows as negatives",
        "Fixed reference", "Precomputed domain",
    ),
}
REQUIRED_BEHAVIORS = {
    "reuse-over-duplicated-extracts",
    "single-truth-not-single-physical-table",
    "observed-versus-scored-population",
    "filter-semantics-metric-integrity",
    "as-of-availability",
    "justified-materialization",
    "human-acceptance-before-publication",
}
# Provider and BI-tool names must not leak into the portable Skill.
FORBIDDEN_TERMS = (
    "openai", "anthropic", "chatgpt", "claude", "gpt", "codex", "gemini", "mcp",
    "tableau", "power bi", "superset", "looker", "qlik",
)
FORBIDDEN_ENVIRONMENT = (r"[A-Za-z]:\\", r"/mnt/", r"/home/", r"icaceresc", r"icaceresc", r"exampleco")
# Peer specialist Skills run about 600-900 words for SKILL.md and 300-900 per reference.
SKILL_WORDS = (400, 1000)
REFERENCE_WORDS = (250, 900)


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def markdown_links(text: str) -> list[str]:
    return re.findall(r"\[[^]]+\]\(([^)]+)\)", text)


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
    if fields.get("name") != "data-analysis" or not fields.get("description"):
        fail("frontmatter must define data-analysis and a description")
    description = fields["description"]
    if len(description) > 1024 or "<" in description or ">" in description:
        fail("frontmatter description has an invalid length or angle bracket")

    for section in REQUIRED_SKILL_SECTIONS:
        if not re.search(rf"(?m)^## {re.escape(section)}$", text):
            fail(f"SKILL.md lacks section: {section}")
    for step in REQUIRED_WORKFLOW_STEPS:
        if text.count(f"**{step}.**") != 1:
            fail(f"SKILL.md must contain one workflow entry for {step}")
    if not (SKILL / CONTRACT_REFERENCE).is_file() or CONTRACT_REFERENCE not in text:
        fail(f"SKILL.md must link existing reference: {CONTRACT_REFERENCE}")
    reference_text = (SKILL / CONTRACT_REFERENCE).read_text(encoding="utf-8")
    for section in REQUIRED_REFERENCE_SECTIONS:
        if not re.search(rf"(?m)^## {re.escape(section)}$", reference_text):
            fail(f"{CONTRACT_REFERENCE} lacks section: {section}")
    if not (SKILL / DECISIONS_REFERENCE).is_file() or DECISIONS_REFERENCE not in text:
        fail(f"SKILL.md must link existing reference: {DECISIONS_REFERENCE}")
    extra = {
        path.relative_to(SKILL).as_posix() for path in SKILL.rglob("*") if path.is_file()
    } - {"SKILL.md", CONTRACT_REFERENCE, DECISIONS_REFERENCE}
    if extra:
        fail(f"unexpected files in Skill: {', '.join(sorted(extra))}")

    all_text = (text + reference_text).lower()
    for topic in REQUIRED_TOPICS:
        if topic not in all_text:
            fail(f"Skill lacks required topic: {topic}")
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


def check_portability() -> None:
    for path in [*SKILL.rglob("*.md"), CASES_FILE]:
        text = path.read_text(encoding="utf-8").lower()
        for term in FORBIDDEN_TERMS:
            if contains_term(text, term):
                fail(f"provider or tool term in {path.name}: {term}")
        for pattern in FORBIDDEN_ENVIRONMENT:
            if re.search(pattern, text):
                fail(f"environment-specific path or name in {path.name}: {pattern}")


def check_budget() -> None:
    skill_words = len(SKILL_FILE.read_text(encoding="utf-8").split())
    if not SKILL_WORDS[0] <= skill_words <= SKILL_WORDS[1]:
        fail(f"SKILL.md has {skill_words} words; expected {SKILL_WORDS[0]}-{SKILL_WORDS[1]}")
    reference_words = len((SKILL / CONTRACT_REFERENCE).read_text(encoding="utf-8").split())
    if not REFERENCE_WORDS[0] <= reference_words <= REFERENCE_WORDS[1]:
        fail(f"{CONTRACT_REFERENCE} has {reference_words} words; expected {REFERENCE_WORDS[0]}-{REFERENCE_WORDS[1]}")
    decision_words = len((SKILL / DECISIONS_REFERENCE).read_text(encoding="utf-8").split())
    if not REFERENCE_WORDS[0] <= decision_words <= REFERENCE_WORDS[1]:
        fail(f"{DECISIONS_REFERENCE} has {decision_words} words; expected {REFERENCE_WORDS[0]}-{REFERENCE_WORDS[1]}")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "data-analysis":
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
        if not isinstance(case.get("input"), dict) or not isinstance(case["input"].get("request"), str):
            fail(f"case {case_id} lacks an input request")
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


def check_toy_denominators() -> None:
    """A scored ranking may include unknown outcomes; observed precision must exclude them."""
    rows = [(0.90, None), (0.80, 1), (0.70, 1), (0.60, 0), (0.50, 0),
            (0.40, 1), (0.30, 0), (0.20, 0), (0.10, 0), (0.05, None)]
    observed = [(score, label) for score, label in rows if label is not None]
    observed_top2 = sorted(observed, reverse=True)[:2]
    scored_top2 = sorted(rows, key=lambda row: row[0], reverse=True)[:2]
    if (len(rows), len(observed)) != (10, 8):
        fail("toy case population changed")
    if not all(label == 1 for _, label in observed_top2):
        fail("observed-label top 2 must contain only positives")
    if scored_top2[0][1] is not None or scored_top2[1][1] != 1:
        fail("scored top 2 must contain one unknown outcome and one positive")
    capture = sum(label == 1 for _, label in observed_top2) / sum(label == 1 for _, label in observed)
    if capture != 2 / 3:
        fail("observed capture of the toy ranking must be 2/3")


def main() -> None:
    check_skill()
    check_portability()
    check_budget()
    check_cases()
    check_toy_denominators()
    print("PASS: data-analysis structural, portability, fixture, and toy-denominator checks")
    print("NOTE: deterministic checks do not prove analytical behavior or dashboard quality")


if __name__ == "__main__":
    main()
