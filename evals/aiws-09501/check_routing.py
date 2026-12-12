"""Check that the Orca Smart Routing table agrees with the observed model catalogs and with the other routing sources.

Usage: python -B evals/aiws-09501/check_routing.py [--catalog evals/aiws-09501/catalog-2026-11-30.json]

Read-only. Exit 0 when every check passes, 1 otherwise. It checks: every model id the routing tables route to is in the
observed catalog of its agent and is not hidden or announced for retirement; in a table row, each effort counts for the model id
named before it, and a Codex model must offer it; the Codex efforts the table lists as offered exist; each representative
case has a route; the Skill and the SOUL block point at the same table; the SOUL block states the fast lane and no role file makes the coordinating agent mandatory.
"""
import argparse
import fnmatch
import json
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
ROUTING = REPO / "integrations" / "orca" / "smart-routing.md"
SKILL = REPO / "skills" / "aiws-orchestration" / "references" / "worker-routing.md"
SOUL = REPO / "integrations" / "orca" / "companion" / "SOUL-block.md"
ROLE_FILES = [REPO / "skills" / "aiws-orchestration" / "references" / "head-of-engineering.md",
              REPO / "integrations" / "orca" / "README.md", REPO / "integrations" / "orca" / "companion" / "README.md"]
MANDATORY = re.compile(r"exactly one Project coordinating agent|one (Project )?coordinating agent per mission", re.I)
CASES = {  # representative case -> text that must start a row of the task table (or a section that owns it)
    "mechanical": "| Mechanical edits", "configuration": "| Configuration, setup", "implementation": "| Implementation",
    "review": "| Independent review", "reading": "| Bulk reading", "image": "| Images",
    "high-risk": "## Strongest setup", "quota insufficient or unknown": "**Quota insufficient or UNKNOWN:**",
}
EFFORT = re.compile(r"`(low|medium|high|xhigh|max|ultra)`")
ID = re.compile(r"`((?:claude|gpt|gemini)-[a-z0-9.\-]+)`(?:\s*/\s*`-(low|medium|high|xhigh)`)?")


def row_efforts(line: str) -> dict:
    """Efforts of one table row by model: an effort belongs to the nearest model id before it in the row (in any
    column), so a later "raise it" column counts for the model it follows."""
    owner, out = None, {}
    for match in re.finditer(ID.pattern + "|" + EFFORT.pattern, line):
        if match.group(1):
            owner = match.group(1)
        elif owner:
            out.setdefault(owner, []).append(match.group(match.lastindex))
    return out


def section(text: str, title: str) -> str:
    start = text.index(title)
    nxt = text.find("\n## ", start + len(title))
    return text[start:nxt if nxt > 0 else len(text)]


def routed_ids(text: str) -> list[tuple[str, str]]:
    """(id, line) for every model id in the two routing tables and the strongest-setup section."""
    out = []
    for title in ("## Models you can route to", "## Task → first choice", "## Strongest setup"):
        body = section(text, title)
        if title == "## Models you can route to":
            body = body.split("**Not routed")[0]
        for line in body.splitlines():
            for match in ID.finditer(line):
                base = match.group(1)
                out.append((base, line))
                if match.group(2):  # `gemini-4-hydrogen-low` / `-medium`
                    out.append((re.sub(r"-(low|medium|high|xhigh)$", "", base) + "-" + match.group(2), line))
    return out


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--catalog", default=str(Path(__file__).with_name("catalog-2026-11-30.json")))
    catalog = json.loads(Path(parser.parse_args().catalog).read_text(encoding="utf-8"))
    text = ROUTING.read_text(encoding="utf-8")
    failures, checked = [], 0
    codex = {m["id"]: m for m in catalog["codex"]["models"]}
    agy = {m["id"] for m in catalog["antigravity"]["models"]}
    leaving = catalog["antigravity"]["leaving_2026_11_30"]
    claude = set(catalog["claude"]["ids"])
    for model, line in routed_ids(text):
        checked += 1
        if model.startswith("claude-") and "`antigravity`" not in line:
            if model not in claude:
                failures.append(f"{model}: not an observed Claude Code id")
        elif model.startswith("gpt-"):
            entry = codex.get(model)
            if not entry:
                failures.append(f"{model}: not in the Codex catalog")
            elif entry["visibility"] != "list" or entry["retirement_at"]:
                failures.append(f"{model}: hidden or retiring in the Codex catalog")
            elif line.lstrip().startswith("|"):  # a table row: each effort belongs to the model id named before it
                for effort in sorted(set(row_efforts(line).get(model, []))):
                    if effort not in entry["effort"]:
                        failures.append(f"{model}: effort {effort} (named after it in its row) not offered")
        elif model.startswith("gemini-"):
            if model not in agy:
                failures.append(f"{model}: not in agy models")
            if any(fnmatch.fnmatch(model, pattern) for pattern in leaving):
                failures.append(f"{model}: retirement announced by Google for 2026-11-30")
    offered = {effort for entry in codex.values() if entry["visibility"] == "list" for effort in entry["effort"]}
    efforts = re.search(r"Effort values offered:.*?Codex (.*?); Antigravity", text, re.S)
    if not efforts:
        failures.append("no 'Effort values offered' sentence for Codex")
    else:
        for effort in set(EFFORT.findall(efforts.group(1))) - offered:
            failures.append(f"Codex effort {effort} is listed as offered but no visible Codex model offers it")
    for case, marker in CASES.items():
        if marker not in text:
            failures.append(f"case '{case}': no route ({marker!r} missing)")
    for line in text.splitlines():
        if "agy -p /usage" in line and ("PowerShell" not in line or "MSYS_NO_PATHCONV=1" not in line):
            failures.append("Antigravity quota line: bare 'agy -p /usage' without PowerShell/MSYS_NO_PATHCONV=1 caveat")
    skill, soul = SKILL.read_text(encoding="utf-8"), SOUL.read_text(encoding="utf-8")
    if "integrations/orca/smart-routing.md" not in skill or "consultant model" not in skill:
        failures.append("Skill worker-routing.md: no link to smart-routing.md or no consultant rule")
    if "integrations/orca/smart-routing.md" not in soul or "Fable only as a selective consultant" not in soul:
        failures.append("SOUL block: no link to smart-routing.md or no Fable rule")
    if "fast lane" not in soul.lower():
        failures.append("SOUL block: no fast lane (one agent by default; a coordinating agent only for long or parallel work)")
    for role in ROLE_FILES:
        if MANDATORY.search(role.read_text(encoding="utf-8")):
            failures.append(f"{role.name}: makes the coordinating agent mandatory for every mission (the fast lane is the default)")
    if re.search(r"`(gemini-3\.8-flash|gemini-4-argon)[^`]*`", skill + soul):
        failures.append("Skill or SOUL block names a model that leaves Antigravity")
    for failure in failures:
        print("FAIL", failure)
    print(f"{'PASS' if not failures else 'FAIL'}: {checked} routed ids, {len(CASES)} cases, 3 sources")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
