"""Check that the Orca routing guide and role files keep their live safety, coverage, link and delegation rules.

Usage: python -B evals/aiws-09501/check_routing.py

Read-only. Exit 0 when every check passes, 1 otherwise. It checks: smart-routing.md covers quota reading, escalation,
cross-family review (never the author's family), named high-risk cases, selective consultancy and policy-not-automation
without a static model snapshot or retired/retiring model ids; the Antigravity quota command is safe on both shells and
the account list is parsed, not displayed; the Skill and the SOUL block point at smart-routing.md; every live role file
states the canonical delegation rule exactly once and has no competing rule.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROUTING = REPO / "integrations" / "orca" / "smart-routing.md"
SKILL = REPO / "skills" / "aiws-orchestration" / "SKILL.md"
SOUL = REPO / "integrations" / "orca" / "companion" / "SOUL-block.md"
ROLE_FILES = [  # live files that state who does a task; SOUL is checked beside them
    SKILL,
    REPO / "integrations" / "orca" / "README.md",
    REPO / "integrations" / "orca" / "companion" / "README.md",
    REPO / "integrations" / "orca" / "companion" / "task-prompt-template.md",
    ROUTING,
    REPO / "project" / "context.md",
]
# A standalone line in every role file, with no alternative delegation policy beside it.
RULE = (
    "Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; "
    "independent cross-family review only for risk (public code, security, data, anything irreversible); "
    "the guard, checks, CI and the Human's decisions stay in every lane."
)
ROLE_MENTION = re.compile(r"\b(?:coordinating\s+agents?|coordinators?)\b", re.I)
CONTROL = r"\b(?:guard|checks|CI)\b"
OPTIONAL = r"\b(?:optional|skips?|skipping|bypass(?:es|ing)?|without)\b"
OPTIONAL_CONTROL = re.compile(rf"{CONTROL}[^.!?]*{OPTIONAL}|{OPTIONAL}[^.!?]*{CONTROL}", re.I)
REQUIRED_TOPICS = {
    "minimum sufficient": "Start small, raise on evidence",
    "strongest setup": "Strongest setup",
    "high-risk irreversible": "irreversible or data-risky",
    "high-risk security": "security-sensitive",
    "high-risk human decision": "Human-level decision",
    "high-risk capability failure": "capability failure",
    "selective consultant": "Selective consultant model",
    "headroom": "## Read the headroom",
    "escalation": "Escalate one step on evidence",
    "cross-family review": "different agent family",
    "never author's family": "never the author's family",
    "fallback": "**Fallback.**",
    "quota insufficient or unknown": "**Quota insufficient or UNKNOWN:**",
    "policy not automation": "## Policy, not automation",
}
STATIC_SNAPSHOT_MARKERS = ("## Models you can route to", "Not routed (observed")
RETIRED_MODELS = re.compile(r"`(gemini-3\.8-flash|gemini-4-argon|gpt-5\.6-(?:sol|terra|luna))[^`]*`")


def name(path: Path) -> str:
    return path.relative_to(REPO).as_posix() if REPO in path.parents else path.name


def main() -> int:
    text = ROUTING.read_text(encoding="utf-8")
    failures = []
    for topic, marker in REQUIRED_TOPICS.items():
        if marker not in text:
            failures.append(f"topic '{topic}': missing required guidance ({marker!r})")
    for marker in STATIC_SNAPSHOT_MARKERS:
        if marker in text:
            failures.append(f"smart-routing.md re-introduces static model snapshot marker {marker!r}")
    for match in re.finditer(r"agy -p /usage", text):  # Git Bash needs the flag on the command; PowerShell does not
        before = text[max(0, match.start() - 40):match.start()]
        if not re.search(r"MSYS_NO_PATHCONV=1 $|PowerShell[^`\n]{0,20}`$", before):
            failures.append("Antigravity quota line: bare 'agy -p /usage' without MSYS_NO_PATHCONV=1 (Git Bash) or PowerShell")
    if re.search(r"orca account list --json", text) and not re.search(r"orca account list --json \| python -c", text):
        failures.append("quota lines: no example that parses 'orca account list --json' without displaying it")
    skill, soul = SKILL.read_text(encoding="utf-8"), SOUL.read_text(encoding="utf-8")
    if "integrations/orca/smart-routing.md" not in skill or "consultant model" not in skill:
        failures.append("Skill SKILL.md: no link to smart-routing.md or no consultant rule")
    if "never the author's family" not in skill:
        failures.append("Skill SKILL.md: missing 'never the author's family' review rule")
    if "integrations/orca/smart-routing.md" not in soul or "Fable only as a selective consultant" not in soul:
        failures.append("SOUL block: no link to smart-routing.md or no Fable rule")
    for role in [SOUL, *ROLE_FILES]:
        role_text = role.read_text(encoding="utf-8")
        lines = role_text.splitlines()
        if lines.count(RULE) != 1:
            failures.append(f"{name(role)}: expected exactly one standalone copy of the canonical delegation rule")
        other_text = "\n".join(line for line in lines if line != RULE)
        broken = ROLE_MENTION.search(other_text) or OPTIONAL_CONTROL.search(other_text)
        if broken:
            failures.append(f"{name(role)}: breaks the delegation rule outside the canonical line: {broken.group(0)!r}")
    if RETIRED_MODELS.search(text + skill + soul):
        failures.append("routing guide, Skill or SOUL block names a retired or retiring model")
    for failure in failures:
        print("FAIL", failure)
    print(f"{'PASS' if not failures else 'FAIL'}: {len(REQUIRED_TOPICS)} topics, {len(ROLE_FILES) + 1} role files")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
