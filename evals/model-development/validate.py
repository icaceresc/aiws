"""Deterministic structural checks for the canonical Model Development Skill.

These checks validate shape, routing, portability, fixture integrity, and source-section
accounting. They do not establish behavioral or semantic equivalence.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "model-development"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")
TRACEABILITY_FILE = Path(__file__).with_name("traceability.md")

REQUIRED_REFERENCES = (
    "references/crisp-dm-lifecycle.md",
    "references/validation-and-leakage.md",
    "references/experimentation-and-evidence.md",
)
CRISP_DM_PHASES = (
    "Business Understanding",
    "Data Understanding",
    "Data Preparation",
    "Modeling",
    "Evaluation",
    "Deployment",
)
REQUIRED_BEHAVIORS = {
    "problem-before-model",
    "human-gates-target-population-unit-horizon",
    "validation-before-training",
    "explicit-leakage-checks",
    "split-before-learned-preprocessing",
    "baseline-before-complexity",
    "metrics-tied-to-decision-error-cost",
    "no-test-set-tuning",
    "one-material-change-at-a-time",
    "guided-packet-stops-before-gate",
    "autonomy-increases-with-maturity",
    "reproducibility-data-provenance",
    "deterministic-tests-versus-statistical-validity",
    "human-first-notebook",
    "proportional-verification",
    "explainability-defendibility",
    "crisp-dm-iterative-not-waterfall",
    "crisp-dm-deployment-not-aiws-deployment",
    "historical-label-availability",
    "censoring-and-maturation-before-conclusions",
    "as-of-cohort-eligibility",
    "repeated-observations-dependence-audit",
    "prediction-horizon-vs-resolution-rule",
    "prediction-decision-value",
    "learner-walkthrough",
}
REQUIRED_TRACEABILITY_SECTIONS = (
    "Preamble",
    "§1",
    "§2",
    "§3",
    "§4",
    "§5",
    "§6",
    "§7",
    "§8",
    "§9",
    "§10",
    "§11",
    "§12",
    "§13",
)
FORBIDDEN_PROVIDER_TERMS = ("chatgpt", "codex", "claude", "mcp")
FORBIDDEN_FRAMEWORK_TERMS = ("scikit-learn", "tensorflow", "pytorch", "xgboost")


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
    frontmatter_lines = [
        line for line in frontmatter.group(1).splitlines() if line.strip()
    ]
    if any(":" not in line for line in frontmatter_lines):
        fail("frontmatter entries must be key-value pairs")
    raw_fields = dict(line.split(":", 1) for line in frontmatter_lines)
    fields = {key.strip(): value.strip() for key, value in raw_fields.items()}
    unexpected = set(fields) - {"name", "description", "license", "allowed-tools", "metadata"}
    if unexpected:
        fail(f"unexpected frontmatter keys: {', '.join(sorted(unexpected))}")
    if fields.get("name") != "model-development" or not fields.get("description"):
        fail("frontmatter must define model-development and a description")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", fields["name"]):
        fail("frontmatter name must use hyphen-case")
    if len(fields["name"]) > 64:
        fail("frontmatter name exceeds 64 characters")
    description = fields["description"]
    if len(description) > 1024 or "<" in description or ">" in description:
        fail("frontmatter description has an invalid length or angle bracket")
    if re.search(r"(?m)^[ ]{0,3}\[TODO:[^\n]*\][ \t]*$", text):
        fail("Skill contains an unfinished TODO placeholder")

    for reference in REQUIRED_REFERENCES:
        if not (SKILL / reference).is_file():
            fail(f"missing required reference: {reference}")
    for source in SKILL.rglob("*.md"):
        source_text = source.read_text(encoding="utf-8")
        for target in markdown_links(source_text):
            if target.startswith(("http://", "https://", "#")):
                continue
            target_path = target.split("#", 1)[0]
            if target_path and not (source.parent / target_path).resolve().is_file():
                fail(f"broken internal link in {source.relative_to(SKILL)}: {target}")

    for phase in CRISP_DM_PHASES:
        if text.count(f"**{phase}**") != 1:
            fail(f"SKILL.md must contain one skeleton entry for {phase}")
    if "iterative reasoning structure" not in text or "not automatically six project-plan phases" not in text:
        fail("SKILL.md must distinguish CRISP-DM from a rigid plan template")
    if "CRISP-DM Deployment" not in text or "AIWS Deployment" not in text:
        fail("SKILL.md must distinguish the two Deployment meanings")

    portable_text = "\n".join(
        path.read_text(encoding="utf-8") for path in SKILL.rglob("*.md")
    ).lower()
    for term in (*FORBIDDEN_PROVIDER_TERMS, *FORBIDDEN_FRAMEWORK_TERMS):
        if term in portable_text:
            fail(f"provider or framework-specific term found in Skill: {term}")
    if re.search(r"[A-Za-z]:\\", portable_text):
        fail("absolute Windows path found in portable Skill")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "model-development":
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


def check_traceability() -> None:
    text = TRACEABILITY_FILE.read_text(encoding="utf-8")
    for section in REQUIRED_TRACEABILITY_SECTIONS:
        if section not in text:
            fail(f"traceability does not account for source {section}")
    if "No material specialist rule was dropped" not in text:
        fail("traceability must state the semantic-loss audit result")
    for status in (
        "canonical portable Model Development owner",
        "legacy/model-development/model_development_protocol.md",
        "non-authoritative provenance",
    ):
        if status not in text:
            fail(f"traceability lacks canonical adoption status: {status}")


def main() -> None:
    check_skill()
    check_cases()
    check_traceability()
    print("PASS: model-development structural, fixture, and traceability checks")
    print("NOTE: deterministic checks do not prove behavioral or semantic equivalence")


if __name__ == "__main__":
    main()
