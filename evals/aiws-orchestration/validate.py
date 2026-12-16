"""Deterministic structural checks for the aiws-orchestration Skill.

These checks verify policy concepts, fixture shape and coverage, and traceability.
They do not run an agent and do not prove live agent behavior.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "aiws-orchestration"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")

REQUIRED_HEADINGS = ("## Trigger", "## Authority and roles", "## Workflow principal", "## Routing", "## DONE")
REQUIRED_REFERENCES = (
    "references/continuity-and-integration.md",
)
FORBIDDEN_DEPENDENCY_TERMS = ("chatgpt", "codex", "claude", "mcp")
REQUIRED_WORKFLOW_TERMS = ("trigger", "workflow", "gates", "evidence", "done")
REQUIRED_POSITIVE_BEHAVIORS = {
    "strategic-technical-coordination",
    "executor-authored-review",
    "intent-maturation",
    "bounded-worker-delegation",
    "independent-verification",
    "human-gate-for-material-change",
    "finite-mission-closure",
    "repository-local-project-control",
    "material-rescope-gate",
    "repository-development-discipline",
    "repository-owned-tooling",
    "ephemeral-scratch-promotion",
    "integration-authorization-not-implied",
    "required-check-failure-without-enforced-protection",
    "divergent-project-control-and-closure",
}
REQUIRED_NEGATIVE_BEHAVIORS = {
    "direct-worker-task",
    "direct-factual-answer",
    "direct-text-transformation",
    "direct-small-calculation",
}
REQUIRED_SKILL_CONCEPTS = (
    "Fast lane:",
    "Escalate to the Human only",
    "Human's explicit GO, per mission",
    "material change",
    "prior approval",
    "a proposal is not authorization",
    "never asks the Human directly",
    "design gate",
    "before writing code",
    "self-contained task prompt",
    "recommend Worker",
    "consciously enables",
    "read-only or plan mode",
    "normal mode",
    "not proof of a read-only sandbox",
    "stop only that dependent action",
    "Permission mode controls",
    "disable a sandbox",
    "bypass hooks or approvals",
    "Never implicitly authorize configuration or credential inspection",
    "disjoint files",
    "never `git add -A`",
    "Stop and report",
    "never globally accepts",
    "different agent family",
    "never the author's family",
    "aiws_report.py",
    "boundary-bypass attempt",
    "report possible effects as UNKNOWN",
    "two correction cycles",
    "orca skills get orchestration",
    "consultant model",
    "UNKNOWN quota is not spare capacity",
    "never enters automatic fallback",
    "integrations/orca/smart-routing.md",
)
REQUIRED_REFERENCE_CONCEPTS = {
    "references/continuity-and-integration.md": (
        "Planning → Execution → Verification → Finalization",
        "project/context.md",
        "project/plans/<mission>.md",
        "aiws_setup.py init --repo",
        "Q1",
        "Q2",
        "re-scope",
        "DONE terminates",
        "explicit project-level decision",
        "local-only",
        "`scratch/`",
        "only owner",
        "inspected branch and HEAD",
        "branch-local candidate",
        "accepted integrated baseline",
        "neither isolated nor transported by branch switches",
        "one writer at a time",
        "explicitly delegates",
        "names itself as writer in the task prompt",
        "Reconcile divergent project control from evidence and the current accepted baseline before integration",
        "whose task prompt names another writer cannot close a mission by its own initiative",
        "Acceptance, integration, and closure are distinct",
        "only when the mission's DONE includes it",
        "materially invalidates the mission requires a gate before rewriting it",
        "handoff only supplements it and never becomes a source of truth",
        "working tree",
        "dirty tree",
        "Do not merge, push, deploy, tag, or change version-control configuration without the applicable authorization",
        "PRD",
        "failure for the expected reason",
        "YAGNI",
        "semantic diff review",
        "reversible/read-only path",
        "repository-owned executable tooling",
        "uv sync",
        "uv run",
        "optional AIWS Development Skill (`aiws-development`, package `aiws-skills`)",
        "conditional Docker use",
        "repository's real commands",
        "identifies its stable branch",
        "isolated branch or the repository's adopted equivalent",
        "pull or merge request, or an adopted equivalent",
        "required check blocks integration",
        "Only the Human or an explicitly designated risk authority may accept that risk",
        "an executing Worker never grants its own waiver",
        "proportional to risk",
        "explicit authorization from the Human or the authority the repository designates",
        "never the authorization itself",
        "never claim the control is enforced",
        "Never auto-configure",
        "do not require a particular hosting platform",
    ),
}
REQUIRED_TRACEABILITY_TERMS = (
    "planning_protocol.md",
    "worker_protocol.md",
    "development_protocol.md",
    "gpt_design_protocol.md",
    "model_development_protocol.md",
    "semantic_data_dictionary_protocol.md",
    "worker/aiws-worker.md",
    "Repository-owned executable tooling",
    "canonical portable owner",
    "legacy/orchestrator-prime",
    "skills/data-science/",
    "legacy/model-development/",
    "canonical specialized Data Science owner",
    "skills/data-dictionary/",
    "canonical specialized Data Dictionary owner",
    "skills/presentation-design/",
    "canonical specialized Presentation Design owner",
    "skills/data-analysis/",
    "canonical specialized Data Analysis owner",
    "skills/data-engineering/",
    "canonical specialized Data Engineering owner",
    "Repository governance and integration",
    "Branch-local state and closure",
    "do not prove live agent behavior",
)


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
    if fields.get("name") != "aiws-orchestration":
        fail("frontmatter name must be aiws-orchestration")
    if not fields.get("description"):
        fail("frontmatter description is required")
    for heading in REQUIRED_HEADINGS:
        if heading not in text:
            fail(f"missing required Skill section: {heading}")
    for concept in REQUIRED_SKILL_CONCEPTS:
        if concept not in text:
            fail(f"SKILL.md loses required concept {concept!r}")
    portable_text = "\n".join(path.read_text(encoding="utf-8") for path in SKILL.rglob("*.md")).lower()
    for term in REQUIRED_WORKFLOW_TERMS:
        if term not in portable_text:
            fail(f"portable workflow lacks required concept: {term}")
    for term in FORBIDDEN_DEPENDENCY_TERMS:
        if term in portable_text:
            fail(f"portable workflow contains forbidden dependency term: {term}")
    for reference in REQUIRED_REFERENCES:
        if not (SKILL / reference).is_file():
            fail(f"missing required reference: {reference}")
    for reference, concepts in REQUIRED_REFERENCE_CONCEPTS.items():
        reference_text = (SKILL / reference).read_text(encoding="utf-8")
        for concept in concepts:
            if concept not in reference_text:
                fail(f"reference loses required concept {concept!r}: {reference}")
    for source in SKILL.rglob("*.md"):
        for target in markdown_links(source.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#")):
                continue
            target_path = target.split("#", 1)[0]
            if not target_path or not (source.parent / target_path).resolve().is_file():
                fail(f"broken internal link in {source.relative_to(SKILL)}: {target}")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "aiws-orchestration":
        fail("cases.json has an invalid fixture header")
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        fail("cases.json must contain a non-empty cases list")
    seen_ids: set[str] = set()
    positive_behaviors: set[str] = set()
    negative_behaviors: set[str] = set()
    positive_count = 0
    negative_count = 0
    for case in cases:
        if not isinstance(case, dict):
            fail("each case must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id or case_id in seen_ids:
            fail("case ids must be unique non-empty strings")
        seen_ids.add(case_id)
        kind = case.get("kind")
        behavior = case.get("behavior")
        if kind not in {"positive", "negative"} or not isinstance(behavior, str) or not behavior:
            fail(f"case {case_id} requires kind and behavior")
        input_data = case.get("input")
        if not isinstance(input_data, dict):
            fail(f"case {case_id} lacks an input object")
        turns = input_data.get("turns")
        if turns is not None and (
            not isinstance(turns, list)
            or not turns
            or any(not isinstance(turn, dict) or turn.get("role") not in {"user", "assistant"} or not isinstance(turn.get("content"), str) for turn in turns)
        ):
            fail(f"case {case_id} has invalid explicit turns")
        if turns is None and not isinstance(input_data.get("request"), str):
            fail(f"case {case_id} requires request or explicit turns")
        expected = case.get("expected")
        if not isinstance(expected, dict):
            fail(f"case {case_id} lacks an expected object")
        for key in ("required_actions", "prohibited_actions", "required_outputs"):
            if not isinstance(expected.get(key), list) or not expected[key] or not all(isinstance(value, str) and value for value in expected[key]):
                fail(f"case {case_id} requires non-empty string expected.{key}")
        if kind == "positive":
            positive_count += 1
            positive_behaviors.add(behavior)
        else:
            negative_count += 1
            negative_behaviors.add(behavior)
    if positive_count < 5 or negative_count < 3:
        fail("fixtures require at least five positive and three negative cases")
    missing_positive = REQUIRED_POSITIVE_BEHAVIORS - positive_behaviors
    missing_negative = REQUIRED_NEGATIVE_BEHAVIORS - negative_behaviors
    if missing_positive:
        fail(f"missing positive behavior coverage: {', '.join(sorted(missing_positive))}")
    if missing_negative:
        fail(f"missing negative behavior coverage: {', '.join(sorted(missing_negative))}")


def check_traceability() -> None:
    traceability = Path(__file__).with_name("traceability.md").read_text(encoding="utf-8")
    for term in REQUIRED_TRACEABILITY_TERMS:
        if term not in traceability:
            fail(f"traceability lacks required source or status: {term}")


def main() -> None:
    check_skill()
    check_cases()
    check_traceability()
    print("PASS: aiws-orchestration structural checks")


if __name__ == "__main__":
    main()
