"""Deterministic structural checks for the data-dictionary Skill."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "data-dictionary"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")

REQUIRED_HEADINGS = (
    "## Activation",
    "## Inputs and boundaries",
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
    "layer-and-lineage-evidence",
    "names-alone-do-not-prove-layer",
    "no-empty-or-invented-layers",
    "lineage-not-a-join",
    "minimal-readme-plus-pages",
    "existing-formal-dictionary-not-downgraded",
    "layer-name-is-not-role",
    "lineage-evidence-strength",
    "derived-map-and-interpretive-guide",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def markdown_links(text: str) -> list[str]:
    return re.findall(r"\[[^]]+\]\(([^)]+)\)", text)


# These exact clauses are a deliberately narrow contract, not a semantic parser.
# A changed clause requires an explicit review and corresponding test update.
GUARDS = {
    "SKILL.md": (
        "Names alone do not establish semantics, grain, ownership, layer classification, lineage, joins or cardinality.",
        "Label Bronze, Silver or Gold only when the layer exists and independent evidence establishes its role; a schema or object name alone is insufficient.",
        "A source database is not automatically persisted Bronze.",
        "Never create empty layers.",
        "Build a Markdown `README.md` index linking to one page per object.",
        "Preserve existing consumer contracts and unique curated knowledge.",
        "Publish a lineage edge only when evidence establishes its actual input and output; otherwise record it as unknown.",
        "Use the DEV/PUBLIC topology when publication needs it or it already exists; do not impose separate stages on every simple dictionary.",
    ),
    "references/semantic-contract.md": (
        "The README may also serve as the interpretive guide.",
        "The object page owns its semantics and physical detail.",
        "When a global map is justified, derive it from the canonical pages rather than making it a second source of truth.",
        "Avoid parallel legacy business-rule sections and redundant cheatsheets.",
        "A source database is not automatically persisted Bronze.",
    ),
    "references/evidence-and-relationships.md": (
        "This vocabulary governs relationship evidence, not lineage evidence.",
        "A lineage edge does not establish a row-level join.",
        "Never combine predicates from separate evidence instances to manufacture a composite join.",
        "Never remove valid curated relations merely because automated evidence is absent.",
    ),
    "references/automation-and-validation.md": (
        "Use the DEV/PUBLIC topology when publication needs it or it already exists; apply its distinct human review, downstream compatibility and sanitization gates then.",
        "It is not mandatory for every simple dictionary.",
    ),
}


def missing_guards(contents: dict[str, str]) -> list[str]:
    return [f"{name}: {clause}" for name, clauses in GUARDS.items()
            for clause in clauses if clause not in contents.get(name, "")]


# A small explicit denylist catches known contradictory assertions even when the
# required guard remains present. It is not natural-language contradiction detection.
CONTRADICTORY_CLAIMS = (
    r"\ba source database is always persisted bronze\b",
    r"\bnames alone establish (?:semantics|lineage|layer classification)\b",
    r"\bpublish lineage edges without evidence\b",
)


def check_skill() -> None:
    contents = {name: (SKILL / name).read_text(encoding="utf-8") for name in GUARDS}
    missing = missing_guards(contents)
    if missing:
        fail("missing or altered guard: " + missing[0])
    text = SKILL_FILE.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if not frontmatter:
        fail("SKILL.md must start with YAML frontmatter")
    fields = dict(re.findall(r"^(name|description):\s*(.+)$", frontmatter.group(1), re.MULTILINE))
    if fields.get("name") != "data-dictionary":
        fail("frontmatter name must be data-dictionary")
    if not fields.get("description"):
        fail("frontmatter description is required")
    for heading in REQUIRED_HEADINGS:
        if heading not in text:
            fail(f"missing required Skill section: {heading}")
    for reference in REQUIRED_REFERENCES:
        if not (SKILL / reference).is_file():
            fail(f"missing required reference: {reference}")
    for source in SKILL.rglob("*.md"):
        for target in markdown_links(source.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#")):
                continue
            if not (source.parent / target.split("#", 1)[0]).resolve().is_file():
                fail(f"broken internal link in {source}: {target}")
    portable_text = "\n".join(path.read_text(encoding="utf-8") for path in SKILL.rglob("*.md")).lower()
    for pattern in CONTRADICTORY_CLAIMS:
        if re.search(pattern, portable_text):
            fail("known contradictory claim: " + pattern)
    for term in FORBIDDEN_DEPLOYMENT_TERMS:
        if term in portable_text:
            fail(f"deployment-specific term found in Skill: {term}")
    for pattern in FORBIDDEN_CROSS_CUTTING_PATTERNS:
        if re.search(pattern, portable_text):
            fail(f"cross-cutting governance term found in Skill: {pattern}")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "data-dictionary":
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
            values = expected.get(key)
            if (not isinstance(values, list) or not values or
                    any(not isinstance(item, str) or len(item.strip()) < 12 for item in values)):
                fail(f"case {case_id} requires meaningful strings in expected.{key}")
    missing = REQUIRED_BEHAVIORS - seen_behaviors
    if missing:
        fail(f"missing required eval behaviors: {', '.join(sorted(missing))}")


def main() -> None:
    check_skill()
    check_cases()
    print("PASS: data-dictionary structural checks")


if __name__ == "__main__":
    main()
