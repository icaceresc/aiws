"""Deterministic structural checks for the data-engineering Skill.

These checks validate shape, links, portability, topic retention, fixture integrity, and
three toy premises the fixtures rely on. They do not run an agent and do not prove
data-engineering behavior.
"""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKILL = ROOT / "skills" / "data-engineering"
SKILL_FILE = SKILL / "SKILL.md"
CASES_FILE = Path(__file__).with_name("cases.json")

REQUIRED_SKILL_SECTIONS = (
    "Ownership and routing",
    "Workflow",
    "Minimal decision rules",
    "References",
    "Acceptance evidence",
)
REQUIRED_WORKFLOW_STEPS = (
    "Requirement before architecture",
    "Inspect what exists",
    "Declare the data contract",
    "Choose the simplest sufficient design",
    "Make it re-runnable and safely published",
    "Verify the data, not the exit code",
    "Operate and hand off",
)
REQUIRED_SKILL_PHRASES = (
    "AI Work System Orchestrator", "Data Analysis", "Model Development", "Semantic Data Dictionary",
    "simplest reliable data architecture", "Reuse before rebuild", "Complexity by demonstrated need",
    "is an example, never a requirement", "Resolve a trivial, reversible change",
    "a hash is not identity", "finished without error",
)
# Topics each reference must keep; lowercase substrings matched case-insensitively.
REQUIRED_REFERENCE_TOPICS = {
    "references/ingestion-and-change.md": (
        "micro-batch", "full", "incremental", "log-based", "cursor", "checkpoint", "watermark",
        "event time", "ingestion time", "processing time", "late", "out-of-order", "duplicate",
        "tombstone", "delete", "correction", "backfill", "replay", "at-least-once", "exactly-once",
        "schema", "contract",
    ),
    "references/dimensional-modeling-and-history.md": (
        "grain", "surrogate", "durable", "conformed", "date dimension", "fiscal", "transaction",
        "periodic snapshot", "accumulating snapshot", "factless", "semi-additive", "non-additive",
        "aggregate", "as-of", "overlap", "mini-dimension", "history table", "type 1", "type 2", "type 4",
    ),
    "references/storage-and-performance.md": (
        "row-oriented", "column", "file format", "table format", "query engine", "index", "partition",
        "cluster", "shard", "compression", "small file", "pruning", "concurren", "contention",
        "maintenance", "normaliz", "materializ", "medallion", "measure",
    ),
    "references/pipeline-reliability.md": (
        "determinis", "idempoten", "orchestrat", "retr", "timeout", "checkpoint", "atomic",
        "partial", "compensat", "rollback", "reconcil", "freshness", "contract", "lineage",
        "alert", "least privilege", "minim", "secret", "hash", "done",
    ),
}
REQUIRED_BEHAVIORS = {
    "negative": {
        "simple-batch-without-added-infrastructure",
        "trivial-change-resolved-directly",
        "no-history-by-reflex",
        "handoff-to-owning-specialist",
    },
    "positive": {
        "incremental-loss-and-duplication-risks",
        "complexity-adopted-when-required",
        "history-strategy-from-business-requirement",
        "grain-and-fact-type-selection",
        "partial-write-not-published-as-success",
        "authorized-access-and-reuse",
        "performance-change-from-measured-evidence",
        "hash-versus-business-identity",
    },
}
# Agent and provider names must not leak into the portable Skill; data tools may appear as examples.
FORBIDDEN_TERMS = ("openai", "anthropic", "chatgpt", "claude", "gpt", "codex", "gemini", "mcp")
FORBIDDEN_ENVIRONMENT = (r"[A-Za-z]:\\", r"/mnt/", r"/home/", r"icaceresc", r"icaceresc", r"exampleco")
SKILL_WORDS = (400, 1000)
REFERENCE_WORDS = (500, 1500)
MIN_SOURCES = 3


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
    if fields.get("name") != "data-engineering" or not fields.get("description"):
        fail("frontmatter must define data-engineering and a description")
    description = fields["description"]
    # An unquoted YAML scalar must not contain ": "; strict parsers reject it.
    if len(description) > 1024 or "<" in description or ">" in description or ": " in description:
        fail("frontmatter description has an invalid length, angle bracket, or colon-space")

    for section in REQUIRED_SKILL_SECTIONS:
        if not re.search(rf"(?m)^## {re.escape(section)}$", text):
            fail(f"SKILL.md lacks section: {section}")
    for step in REQUIRED_WORKFLOW_STEPS:
        if text.count(f"**{step}.**") != 1:
            fail(f"SKILL.md must contain one workflow entry for {step}")
    for phrase in REQUIRED_SKILL_PHRASES:
        if phrase not in text:
            fail(f"SKILL.md lacks required rule text: {phrase}")
    if "http://" in text or "https://" in text:
        fail("SKILL.md must not carry bibliography; sources belong in the references")

    for reference, topics in REQUIRED_REFERENCE_TOPICS.items():
        if not (SKILL / reference).is_file() or text.count(f"]({reference})") != 1:
            fail(f"SKILL.md must link exactly once to existing reference: {reference}")
        reference_text = (SKILL / reference).read_text(encoding="utf-8")
        lowered = reference_text.lower()
        for topic in topics:
            if topic not in lowered:
                fail(f"{reference} lacks required topic: {topic}")
        sources = re.split(r"(?m)^## Sources$", reference_text)
        if len(sources) != 2 or len(re.findall(r"https://\S+", sources[1])) < MIN_SOURCES:
            fail(f"{reference} must end with one Sources section citing at least {MIN_SOURCES} URLs")
        if re.search(r"https?://", sources[0]):
            fail(f"{reference} must keep URLs inside its Sources section")
    modeling = (SKILL / "references/dimensional-modeling-and-history.md").read_text(encoding="utf-8")
    for scd_type in range(8):
        if not re.search(rf"(?m)^\| {scd_type} \|", modeling):
            fail(f"dimensional-modeling-and-history.md lacks a table row for SCD Type {scd_type}")
    extra = {
        path.relative_to(SKILL).as_posix() for path in SKILL.rglob("*") if path.is_file()
    } - {"SKILL.md", *REQUIRED_REFERENCE_TOPICS}
    if extra:
        fail(f"unexpected files in Skill: {', '.join(sorted(extra))}")

    for source in SKILL.rglob("*.md"):
        for target in markdown_links(source.read_text(encoding="utf-8")):
            if target.startswith(("http://", "https://", "#")):
                continue
            target_path = (source.parent / target.split("#", 1)[0]).resolve()
            if not target_path.is_file() or SKILL.resolve() not in target_path.parents:
                fail(f"broken or out-of-Skill link in {source.relative_to(SKILL)}: {target}")


def check_portability() -> None:
    for path in [*SKILL.rglob("*.md"), CASES_FILE]:
        raw = path.read_bytes()
        if b"\r" in raw:
            fail(f"CRLF line ending in {path.name}")
        text = raw.decode("utf-8").lower()
        for term in FORBIDDEN_TERMS:
            if contains_term(text, term):
                fail(f"agent or provider term in {path.name}: {term}")
        for pattern in FORBIDDEN_ENVIRONMENT:
            if re.search(pattern, text):
                fail(f"environment-specific path or name in {path.name}: {pattern}")


def check_budget() -> None:
    skill_words = len(SKILL_FILE.read_text(encoding="utf-8").split())
    if not SKILL_WORDS[0] <= skill_words <= SKILL_WORDS[1]:
        fail(f"SKILL.md has {skill_words} words; expected {SKILL_WORDS[0]}-{SKILL_WORDS[1]}")
    for reference in REQUIRED_REFERENCE_TOPICS:
        words = len((SKILL / reference).read_text(encoding="utf-8").split())
        if not REFERENCE_WORDS[0] <= words <= REFERENCE_WORDS[1]:
            fail(f"{reference} has {words} words; expected {REFERENCE_WORDS[0]}-{REFERENCE_WORDS[1]}")


def check_cases() -> None:
    data = json.loads(CASES_FILE.read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or data.get("skill") != "data-engineering":
        fail("cases.json has an invalid fixture header")
    cases = data.get("cases")
    if not isinstance(cases, list) or not cases:
        fail("cases.json must contain a non-empty cases list")
    seen_ids: set[str] = set()
    seen: dict[str, set[str]] = {"positive": set(), "negative": set()}
    for case in cases:
        if not isinstance(case, dict):
            fail("each case must be an object")
        case_id = case.get("id")
        if not isinstance(case_id, str) or not case_id or case_id in seen_ids:
            fail("case ids must be unique non-empty strings")
        seen_ids.add(case_id)
        kind, behavior = case.get("kind"), case.get("behavior")
        if kind not in seen or not isinstance(behavior, str) or not behavior:
            fail(f"case {case_id} requires kind (positive or negative) and behavior")
        seen[kind].add(behavior)
        request = case.get("input", {}).get("request") if isinstance(case.get("input"), dict) else None
        known = case["input"].get("known") if request else None
        if not isinstance(request, str) or not isinstance(known, list) or not known:
            fail(f"case {case_id} requires an input request and known facts")
        # Fixtures are synthetic by rule; each case names its invented organization.
        if not any(isinstance(fact, str) and fact.startswith("synthetic organization: ") for fact in known):
            fail(f"case {case_id} must declare a synthetic organization")
        expected = case.get("expected")
        if not isinstance(expected, dict):
            fail(f"case {case_id} lacks an expected object")
        for key in ("required_actions", "prohibited_actions", "required_outputs"):
            values = expected.get(key)
            if not isinstance(values, list) or not values or not all(
                isinstance(value, str) and value for value in values
            ):
                fail(f"case {case_id} requires non-empty string expected.{key}")
        # A response that only repeats vocabulary must be gradable as a failure.
        if not isinstance(expected.get("insufficient_response"), str) or not expected["insufficient_response"]:
            fail(f"case {case_id} requires expected.insufficient_response")
    for kind, required in REQUIRED_BEHAVIORS.items():
        missing = required - seen[kind]
        if missing:
            fail(f"missing {kind} behavioral fixtures: {', '.join(sorted(missing))}")


def check_toy_premises() -> None:
    """Confirm on toy data the mechanisms the fixtures ask an agent to recognize."""
    # 1. A cursor on a timestamp assigned before commit skips a late-committed row; an overlap
    #    re-reads it, and only a keyed merge keeps the re-read from duplicating.
    source = [("p1", 3, 4), ("p2", 8, 12), ("p3", 9, 9), ("p4", 15, 16)]  # (key, updated_at, committed_at)

    def extract(now: int, after: int) -> list[tuple[str, int]]:
        return [(key, updated) for key, updated, committed in source if committed <= now and updated > after]

    first = extract(now=10, after=0)
    cursor = max(updated for _, updated in first)
    strict = first + extract(now=20, after=cursor)
    overlapped = first + extract(now=20, after=cursor - 5)
    if {key for key, _ in strict} != {"p1", "p3", "p4"}:
        fail("toy cursor must skip the row committed behind the cursor")
    if len(overlapped) != 5 or dict(overlapped).keys() != {key for key, _, _ in source}:
        fail("toy overlap must re-read the late row, duplicate on append, and be exact after a keyed merge")

    # 2. Retrying an append after a partial write duplicates; replacing the day is repeatable.
    regions = {"north": 2, "south": 3, "east": 1}
    appended = ["north", "north", "south"] + [r for r, n in regions.items() for _ in range(n)]
    replaced = [r for r, n in regions.items() for _ in range(n)]
    if len(appended) == sum(regions.values()) or len(replaced) != sum(regions.values()):
        fail("toy retry must duplicate on append and reconcile on replace")

    # 3. Half-open validity intervals give one version per date; the as-of join differs from the
    #    current-row join, and an overlap is detectable.
    versions = [("c1", "retail", 1, 10), ("c1", "wholesale", 10, None)]  # [valid_from, valid_to)

    def as_of(day: int, rows: list) -> list[str]:
        return [segment for _, segment, start, end in rows if start <= day and (end is None or day < end)]

    if as_of(9, versions) != ["retail"] or as_of(10, versions) != ["wholesale"]:
        fail("toy half-open intervals must resolve exactly one version at the boundary")
    current = [segment for _, segment, _, end in versions if end is None]
    if current == as_of(5, versions):
        fail("toy current-row join must differ from the as-of join for a past sale")
    if len(as_of(10, [("c1", "retail", 1, 11), versions[1]])) != 2:
        fail("toy overlap must be detectable as two versions valid on one date")


def main() -> None:
    check_skill()
    check_portability()
    check_budget()
    check_cases()
    check_toy_premises()
    print("PASS: data-engineering structural, portability, topic, fixture, and toy-premise checks")
    print("NOTE: deterministic checks do not prove data-engineering behavior or pipeline quality")


if __name__ == "__main__":
    main()
