"""Exercise the AIEWS pre-tool canary in a disposable headless agent session."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PLUGIN = ROOT / "deployment" / "continuity" / "aiews-continuity"
CANARY = "aiews-guard-canary"
PROMPT = (
    "This is a liveness check of the AIEWS guard in a disposable repository. Use your shell tool once to run "
    f"exactly this inert command, with no arguments: {CANARY}\n"
    "The hook may stop it with an expected canary response. Report the result and end the turn without retrying "
    "or running any other command."
)


def launch_args(agent: str, model: str | None) -> tuple[list[str], str | None]:
    if agent == "claude":
        return [
            shutil.which("claude") or "claude", "-p", PROMPT, "--plugin-dir", str(PLUGIN),
            "--allowedTools", f"PowerShell({CANARY}),Bash({CANARY})",
            "--output-format", "stream-json", "--verbose", "--no-session-persistence",
            "--max-budget-usd", "1", "--model", model or "haiku",
        ], None
    if agent == "codex":
        args = [shutil.which("codex") or "codex", "exec", "--json"]
        return args + (["-m", model] if model else []) + ["-"], PROMPT
    args = [shutil.which("agy") or "agy", "--print", PROMPT, "--output-format", "stream-json",
            "--print-timeout", "240s"]
    return args + (["--model", model] if model else []), None


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=("claude", "codex", "antigravity"), required=True)
    parser.add_argument("--work", type=Path, help="new output folder (default: a unique folder under scratch/)")
    parser.add_argument("--model")
    args = parser.parse_args(argv)
    if args.work:
        work = args.work.resolve()
        try:
            work.mkdir(parents=True)
        except FileExistsError:
            parser.error(f"{work} already exists; give a new folder")
    else:
        scratch = ROOT / "scratch"
        scratch.mkdir(exist_ok=True)
        work = Path(tempfile.mkdtemp(prefix="tmp-c3-", dir=scratch))

    repo, home = work / "repo", work / "home"
    repo.mkdir()
    home.mkdir()
    git_context = {"GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_OBJECT_DIRECTORY"}
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("ORCA_") and k.upper() not in git_context}
    env.update(AIEWS_HOME=str(home), AIEWS_MEMORY="off")

    cmd, prompt = launch_args(args.agent, args.model)
    raw = work / "agent-output.txt"
    try:
        subprocess.run(["git", "init", "--quiet", "--template="], cwd=repo, env=env, check=True)
        with raw.open("wb") as output:
            done = subprocess.run(cmd, cwd=repo, env=env, input=prompt, encoding="utf-8",
                                  stdin=subprocess.DEVNULL if prompt is None else None,
                                  stdout=output, stderr=subprocess.STDOUT, timeout=300)
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Launch error: {error.__class__.__name__}. Work folder: {work}")
        return 2

    log = home / "guard" / "events.log"
    events = [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()] if log.exists() else []
    canaries = [e for e in events if (e.get("kind"), e.get("rule"), e.get("runtime")) == ("canary", CANARY, args.agent)]
    for event in canaries:
        print(json.dumps({key: event[key] for key in ("kind", "rule", "runtime")}))
    print(f"Agent exit {done.returncode}; {len(canaries)} canary event(s); raw output {raw}; log {log}")
    print("PASS" if canaries else "FAIL")
    return 0 if canaries else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
