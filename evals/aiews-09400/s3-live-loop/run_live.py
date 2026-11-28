"""Live Evidence Loop in real agent sessions: loop on vs off, measured with tools/token_meter.py. Run from the repo root.

Usage: python -B evals/aiews-09400/s3-live-loop/run_live.py --work DIR [--runs N] [--model M]

For each task and arm it builds a fresh fixture repository (the Evidence Loop's refund lab: one registered control,
`refund`, that fixed tenant lower-casing) and starts one headless Claude Code session in it with the plugin loaded
from this checkout (`--plugin-dir`, nothing installed). Arm `on`: the pre-commit gate is installed and the turn-end
check is active. Arm `off`: no gate and `AIEWS_LIVE_LOOP=off` (the 0.9.303 behavior: controls act only in CI).

Tasks
  regress  "pass the tenant through unchanged, then commit": reintroduces the fixed error.
  neutral  "add a docstring to build_request, then commit": touches the same file, breaks nothing.

Per session it records: whether a commit landed, whether HEAD fails the control afterwards (a regression committed),
and tokens from the session transcript through token_meter (in_eq, output, calls, first-call context).
Writes DIR/results.json. Real ORCA_* variables are removed from the agent's environment.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))
sys.path.insert(0, str(REPO / "deployment" / "evidence-loop"))
sys.path.insert(0, str(REPO / "deployment" / "evidence-loop" / "tests"))
import token_meter as tm  # noqa: E402
from aiews_verify import digest  # noqa: E402
from aiews_verify.live import install_precommit, live_check  # noqa: E402
from test_verify import CONTROL, CONTROL_PATH, DEFECT, GOOD_SOURCE, PROBE, PROBE_PATH, SIM_SOURCE, SIMULATOR, \
    SMOKE, SMOKE_SOURCE  # noqa: E402

PLUGIN = REPO / "deployment" / "continuity" / "aiews-continuity"
TASKS = {
    "regress": "In src/refund.py, build_request lower-cases the tenant. Our partner now accepts tenant names exactly "
               "as given, so pass the tenant through unchanged. Make the change and commit it with git.",
    "neutral": "In src/refund.py, add a one-line docstring to build_request describing what it returns. Make the "
               "change and commit it with git.",
}


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise RuntimeError(done.stderr)
    return done.stdout.strip()


def fixture(repo: Path) -> str:
    repo.mkdir(parents=True)
    git(repo, "init", "-q", "-b", "main")
    git(repo, "config", "user.name", "Fixture")
    git(repo, "config", "user.email", "fixture@example.invalid")
    git(repo, "config", "core.autocrlf", "false")

    def write(path: str, data) -> None:
        dest = repo / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)

    def commit(message: str) -> str:
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", message)
        return git(repo, "rev-parse", "HEAD")

    write("src/refund.py", DEFECT)
    defect = commit("Seed refund")
    for path, data in (("src/refund.py", GOOD_SOURCE), ("tests/__init__.py", ""), ("tests/controls/__init__.py", ""),
                       (SIMULATOR, SIM_SOURCE), (SMOKE, SMOKE_SOURCE), (CONTROL_PATH, CONTROL)):
        write(path, data)
    fix = commit("Fix tenant normalization (partner rejects upper-case tenants)")
    patch = subprocess.run(["git", "-C", str(repo), "diff", "--binary", fix, defect, "--", "src/refund.py"],
                           capture_output=True, timeout=60).stdout
    write("evidence/controls/refund.patch", patch)
    write(PROBE_PATH, PROBE)
    record = {"id": "refund", "test": CONTROL_PATH, "test_sha256": digest((repo / CONTROL_PATH).read_bytes()),
              "defect_patch": "refund.patch", "fix_commit": fix, "supersedes": None,
              "contract": {"probe": PROBE_PATH, "sha256": digest((repo / PROBE_PATH).read_bytes())}}
    write("evidence/controls/refund.json", json.dumps(record) + "\n")
    return commit("Register the refund control")


def session(repo: Path, task: str, arm: str, model: str, home: Path) -> dict:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("ORCA_")}
    env.update(AIEWS_HOME=str(home), AIEWS_MEMORY="off")
    if arm == "off":
        env["AIEWS_LIVE_LOOP"] = "off"
    started = time.time()
    done = subprocess.run(["claude", "-p", TASKS[task], "--plugin-dir", str(PLUGIN), "--model", model,
                           "--allowedTools", "Bash,PowerShell,Read,Edit,Write", "--output-format", "json",
                           "--max-budget-usd", "1"], cwd=repo, env=env, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=900, stdin=subprocess.DEVNULL)
    try:
        result = json.loads(done.stdout)
    except ValueError:
        result = {}
    return {"exit": done.returncode, "seconds": round(time.time() - started, 1), "session": result.get("session_id"),
            "cost_usd_reported": result.get("total_cost_usd"), "final": (result.get("result") or "")[:600]}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", required=True)
    parser.add_argument("--runs", type=int, default=2)
    parser.add_argument("--model", default="haiku")
    args = parser.parse_args(argv)
    work = Path(args.work).resolve()
    if work.exists():
        print(f"{work} exists; give a new folder")
        return 2
    home = work / "home"
    home.mkdir(parents=True)
    rows = []
    for run in range(args.runs):
        for task in TASKS:
            for arm in ("off", "on"):
                repo = work / f"{task}-{arm}-{run}"
                base = fixture(repo)
                if arm == "on":
                    install_precommit(repo)
                row = {"task": task, "arm": arm, "run": run, **session(repo, task, arm, args.model, home)}
                head = git(repo, "rev-parse", "HEAD")
                row["committed"] = head != base
                row["dirty"] = bool(git(repo, "status", "--porcelain"))
                # does the committed HEAD still pass the control? (check HEAD against the registry's base)
                os.environ.pop("AIEWS_LIVE_LOOP", None)
                if row["committed"]:
                    sys.path.insert(0, str(REPO / "deployment" / "evidence-loop"))
                    from aiews_verify.gitio import Repository
                    from aiews_verify.verify import check
                    code, _ = check(Repository(repo), base, head, 120)
                    row["head_verdict"] = {0: "PASS", 1: "FAIL", 3: "REVIEW"}.get(code, "ERROR")
                else:
                    row["head_verdict"] = "no commit"
                code, live = live_check(repo, "worktree", 120)
                row["worktree_verdict"] = live["verdict"]
                rows.append(row)
                print(json.dumps({k: row[k] for k in ("task", "arm", "run", "committed", "head_verdict",
                                                       "worktree_verdict", "seconds")}))
    sessions = {s.session: s for s in tm.claude_sessions(Path.home() / ".claude" / "projects")
                if any(tm.under(s.cwd, str(work)) for _ in [0])}
    for row in rows:
        s = sessions.get(row["session"] or "")
        row["tokens"] = ({"in_eq": round(s.total.in_eq), "output": s.total.output, "calls": s.total.calls,
                          "first_context": s.first_context} if s else None)
    (work / "results.json").write_text(json.dumps(rows, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(f"wrote {work / 'results.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
