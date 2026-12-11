#!/usr/bin/env python3
"""Measure what AIWS adds to an agent session: fixed context per session and hook cost.

Reproducible, read-only on the installed home, offline. It never prints a secret and never writes outside a new
`scratch/tmp-*` folder it removes. Tokens are an estimate (UTF-8 bytes / 4, rounded up): the same rule for baseline and
candidate, so only the difference matters; it is not a provider's exact count.

Fixed cost per session (what the model reads before the first prompt)
  * instructions: the Worker contract installed as the global CLAUDE.md / AGENTS.md
  * skill listing: name + description of every Skill (the body loads only when the Skill is used)
  * hook context: the additionalContext the SessionStart hooks inject (memory recall, active plan)
  * SOUL block: the managed AIWS block of an Orca bot (only sessions of that bot)
Hook cost: latency (p50/p95 over --runs, each hook alone and the whole event run in parallel as the harness does,
optionally with --concurrent agents starting at once) and output size; events with a hook per tool call.

Examples (from the repository root)
  python -B tools/measure_overhead.py --label candidate --continuity deployment/continuity/aiws-continuity \
      --skills skills --worker-file worker/aiws-worker.md --json scratch/candidate.json
  python -B tools/measure_overhead.py --label installed            # the live ~/.aiws install, as it is today
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import os
import re
import secrets
import shutil
import statistics
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WATCHDOG_S = 10  # the hook entry answers and exits at 11 s: a sample past 10 s is a watchdog-shaped (partial) result
TOOL_EVENTS = ("PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionRequest")


def tokens(text: str) -> int:
    return math.ceil(len(text.encode("utf-8")) / 4)


def frontmatter(path: Path) -> dict:
    match = re.match(r"^---\r?\n(.*?)\r?\n---", path.read_text(encoding="utf-8"), re.S)
    out: dict = {}
    for line in (match.group(1) if match else "").splitlines():
        key, _, value = line.partition(":")
        if key.strip() in ("name", "description") and value.strip():
            out[key.strip()] = value.strip().strip("\"'")
    return out


def skill_listing(skills: Path, prefix: str) -> str:
    rows = []
    for skill in sorted(skills.glob("*/SKILL.md")):
        meta = frontmatter(skill)
        rows.append(f"- {prefix}{meta.get('name', skill.parent.name)}: {meta.get('description', '')}")
    return "\n".join(rows)


def soul_block(path: Path) -> str:
    text = path.read_text(encoding="utf-8-sig")
    match = re.search(r"^<!-- BEGIN (AIWS|AIEWS) (Head of Engineering|Strategic Companion) [^\n]* -->\n"
                      r".*?^<!-- END \1 \2 -->$", text, re.M | re.S)
    return match.group(0) if match else ""


def percentile(values: list[float], q: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, max(0, math.ceil(q * len(ordered)) - 1))]


def hook_commands(plugin: Path, runtime: str) -> dict[str, list[dict]]:
    """event -> list of {name, argv|command, env}: the hooks as the harness would launch them on this OS."""
    hooks_dir = plugin / "hooks"
    if runtime == "claude":
        data = json.loads((hooks_dir / "hooks.json").read_text(encoding="utf-8"))["hooks"]
    else:
        data = json.loads((hooks_dir / "codex-hooks.json").read_text(encoding="utf-8"))["hooks"]
    env = dict(os.environ, **({"CLAUDE_PLUGIN_ROOT": str(plugin)} if runtime == "claude" else {"PLUGIN_ROOT": str(plugin)}))
    out: dict[str, list[dict]] = {}
    for event, groups in data.items():
        for group in groups:
            for hook in group.get("hooks", []):
                if runtime == "claude":
                    argv = [hook["command"], *[a.replace("${CLAUDE_PLUGIN_ROOT}", str(plugin)) for a in hook.get("args", [])]]
                    spec = {"argv": argv}
                else:
                    command = hook.get("commandWindows") if os.name == "nt" and hook.get("commandWindows") else hook["command"]
                    spec = {"command": command.replace("${PLUGIN_ROOT}", str(plugin))}
                out.setdefault(event, []).append({"name": hook.get("statusMessage", event), "env": env,
                                                  "timeout": hook.get("timeout"), **spec})
    return out


def run_hook(spec: dict, payload: dict) -> tuple[float, str, int]:
    started = time.perf_counter()
    if "argv" in spec:
        argv, shell = spec["argv"], False
    elif os.name == "nt":  # Codex runs a Windows hook as `powershell.exe -NoProfile -Command <commandWindows>`
        argv, shell = ["powershell.exe", "-NoProfile", "-Command", spec["command"]], False
    else:
        argv, shell = spec["command"], True
    try:
        done = subprocess.run(argv, shell=shell, input=json.dumps(payload), capture_output=True, text=True,
                              env=spec["env"], timeout=60, encoding="utf-8", errors="replace")
    except subprocess.TimeoutExpired:  # a hung hook is a failed sample, not a reason to abort the measurement
        return 60000.0, "", 124
    return (time.perf_counter() - started) * 1000, done.stdout, done.returncode


def injected(stdout: str) -> str:
    try:
        data = json.loads(stdout)
    except ValueError:
        return stdout
    return (data.get("hookSpecificOutput", {}).get("additionalContext") or data.get("reason") or "") if isinstance(data, dict) else ""


def measure_runtime(plugin: Path, runtime: str, cwd: Path, runs: int, concurrent_agents: int, tmp: Path) -> dict:
    commands = hook_commands(plugin, runtime)
    db = tmp / f"memory-{runtime}.db"
    live = Path(os.environ.get("AIWS_MEMORY_DB") or Path.home() / ".aiws" / "memory" / "memory.db")
    if live.is_file():
        shutil.copyfile(live, db)  # the real size of the store, never the live file itself
    for spec in (s for specs in commands.values() for s in specs):
        spec["env"] = dict(spec["env"], AIWS_MEMORY_DB=str(db), AIEWS_HOME=str(tmp / "no-aiews-home"))  # nothing to migrate from
    result: dict = {"events": {}, "tool_call_events": {}}
    for event, specs in commands.items():
        if event in TOOL_EVENTS:
            result["tool_call_events"][event] = [s["name"] for s in specs]
    for event in ("SessionStart", "Stop"):
        specs = commands.get(event, [])
        rows = []
        for spec in specs:
            # what a normal SessionStart run must print: Agent Memory's recall always does (0.9.301's memory hook, the merged
            # entry); project ensure and an idle continuity core legitimately print nothing. Declared, not learned from
            # the samples, so an always-blank hook is a failure too.
            spec["expects_output"] = event == "SessionStart" and any(k in spec["name"].lower() for k in ("memor", "context"))
            times, sizes, texts, failed, bad = [], [], [], 0, 0
            for i in range(runs):
                payload = {"session_id": f"measure-{secrets.token_hex(4)}", "cwd": str(cwd), "hook_event_name": event,
                           "source": "startup"}
                if event == "Stop":  # memory Stop needs the session SessionStart registered
                    for s in commands["SessionStart"]:
                        run_hook(s, payload)
                ms, out, code = run_hook(spec, payload)
                bad += code != 0 or ms > min(spec.get("timeout") or 1e9, WATCHDOG_S) * 1000 or (
                    bool(spec.get("expects_output")) and not out.strip())  # the union: one invocation, counted once
                failed += code != 0
                times.append(ms)
                sizes.append(len(out.encode("utf-8")))
                texts.append(injected(out))
            rows.append({"hook": spec["name"], "p50_ms": round(statistics.median(times)), "p95_ms": round(percentile(times, .95)),
                         "stdout_bytes": max(sizes), "context_tokens": tokens(texts[-1]), "failed_runs": failed,
                         "over_deadline_runs": sum(ms > min(spec.get("timeout") or 1e9, WATCHDOG_S) * 1000 for ms in times),
                         "empty_runs": sum(s == 0 for s in sizes) if spec.get("expects_output") else 0, "bad_runs": bad,
                         "deadline_s": spec.get("timeout")})
        walls, contexts, parallel_failed, parallel_over = [], [], 0, 0
        for _ in range(runs):
            sid = f"measure-{secrets.token_hex(4)}"
            batches = max(1, concurrent_agents)
            payloads = [{"session_id": f"{sid}-{k}", "cwd": str(cwd), "hook_event_name": event, "source": "startup"}
                        for k in range(batches)]
            if event == "Stop":
                for p in payloads:
                    for s in commands["SessionStart"]:
                        run_hook(s, p)
            started = time.perf_counter()
            with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, len(specs)) * batches) as pool:
                futures = [pool.submit(run_hook, s, p) for p in payloads for s in specs]
                outputs = [f.result() for f in futures]
            walls.append((time.perf_counter() - started) * 1000)
            parallel_failed += sum(
                o[2] != 0 or o[0] > min(specs[i % len(specs)].get("timeout") or 1e9, WATCHDOG_S) * 1000
                or (bool(specs[i % len(specs)].get("expects_output")) and not o[1].strip())
                for i, o in enumerate(outputs))  # the union per invocation: failed, late or blank-when-it-must-speak
            parallel_over = 0  # folded into parallel_failed above: one count per invocation
            contexts.append(sum(tokens(injected(o[1])) for o in outputs[:len(specs)]))
        result["events"][event] = {
            "hooks": rows, "processes_per_event": len(specs),
            "sum_p50_ms": sum(r["p50_ms"] for r in rows),
            "wall_parallel_p50_ms": round(statistics.median(walls)), "wall_parallel_p95_ms": round(percentile(walls, .95)),
            "concurrent_agents": max(1, concurrent_agents), "injected_tokens": contexts[-1] if contexts else 0,
            "parallel_failed_runs": parallel_failed, "parallel_over_deadline_runs": parallel_over}
    return result


def scenario(tmp: Path, active: bool, remote: str) -> Path:
    """A synthetic repository, so baseline and candidate see the same project: with or without an active plan, and an
    `origin` remote so Agent Memory recalls the memories of that project (the live store's real size)."""
    repo = tmp / f"repo-{'plan' if active else 'idle'}-{secrets.token_hex(3)}"
    (repo / "project" / "plans").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    if remote:
        subprocess.run(["git", "-C", str(repo), "remote", "add", "origin", remote], check=True)
    if active:
        context = (REPO / "project" / "context.md").read_text(encoding="utf-8")
        context = re.sub(r"^active_plan:.*$", "active_plan: plans/m.md", context, flags=re.M)
    else:
        context = "# Context\n\nactive_plan: none\n"
    (repo / "project" / "context.md").write_text(context, encoding="utf-8")
    if active:
        done = "\n".join(f"- [x] done {i}: evidence line of typical length" for i in range(10))
        todo = "\n".join(f"- [ ] step {i}: a representative open step with the evidence it needs" for i in range(12))
        notes = "Authorizations and notes for whoever continues. " * 40
        (repo / "project" / "plans" / "m.md").write_text(
            f"# Mission\n\nObjective: representative plan.\n\nstatus: active\ncommits: authorized\n{done}\n{todo}\n{notes}\n",
            encoding="utf-8")
    return repo


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--label", default="run")
    ap.add_argument("--home", default=str(Path.home()), help="home whose CLAUDE.md / AGENTS.md hold the Worker contract")
    ap.add_argument("--plugins", default=None,
                    help="root with claude/ and codex/ channels (the live ~/.aiws/channels by default; a build output "
                         "folder otherwise)")
    ap.add_argument("--continuity", default=None,
                    help="a source aiws-continuity folder used for both agents (candidate: deployment/continuity/aiws-continuity)")
    ap.add_argument("--skills", default=None, help="a Skills folder used for both agents (candidate: skills)")
    ap.add_argument("--worker-file", default=None, help="Worker contract to count (default: <home>/.claude/CLAUDE.md)")
    ap.add_argument("--soul", default=None, help="a bot SOUL.md whose managed AIWS block is counted")
    ap.add_argument("--remote", default="https://github.com/icaceresc/aiws.git",
                    help="origin of the synthetic project: its memories are the ones recalled ('' for none)")
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--concurrent", type=int, default=1, help="agents starting at once for the parallel wall time")
    ap.add_argument("--json", default=None, help="also write the result here")
    args = ap.parse_args()

    home = Path(args.home)
    channels = Path(args.plugins) if args.plugins else Path.home() / ".aiws" / "channels"
    worker = Path(args.worker_file) if args.worker_file else home / ".claude" / "CLAUDE.md"
    tmp = REPO / "scratch" / f"tmp-{secrets.token_hex(4)}"
    tmp.mkdir(parents=True)
    out: dict = {"label": args.label, "method": "tokens = ceil(utf-8 bytes / 4); latency = wall time of the hook command "
                 "as the harness launches it on this OS", "platform": sys.platform}
    try:
        worker_text = worker.read_text(encoding="utf-8")
        out["instructions"] = {"file": worker.name, "bytes": len(worker_text.encode()), "tokens": tokens(worker_text)}
        agents: dict = {}
        for runtime in ("claude", "codex"):
            channel = channels / runtime
            plugin = Path(args.continuity) if args.continuity else channel / "aiws-continuity"
            skills = Path(args.skills) if args.skills else channel / "aiws" / "skills"
            if not (plugin / "hooks").is_dir() or not skills.is_dir():
                agents[runtime] = {"missing": str(plugin)}
                continue
            listing = skill_listing(skills, "aiws:")
            entry = {"skill_listing_tokens": tokens(listing), "skills": len(listing.splitlines())}
            entry.update(measure_runtime(plugin, runtime, scenario(tmp, False, args.remote), args.runs, args.concurrent, tmp))
            plan = measure_runtime(plugin, runtime, scenario(tmp, True, args.remote), max(3, args.runs // 2), 1, tmp)
            entry["with_active_plan_injected_tokens"] = plan["events"]["SessionStart"]["injected_tokens"]
            entry["with_active_plan_failed_or_late_runs"] = sum(
                h["bad_runs"] for ev in plan["events"].values() for h in ev["hooks"]) + sum(
                ev["parallel_failed_runs"] + ev["parallel_over_deadline_runs"] for ev in plan["events"].values())
            agents[runtime] = entry
        out["agents"] = agents
        if args.soul:
            block = soul_block(Path(args.soul))
            out["soul_block"] = {"bytes": len(block.encode()), "tokens": tokens(block)}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"## AIWS overhead: {args.label}\n")
    print(f"Worker contract ({worker.name}): {out['instructions']['bytes']} B, ~{out['instructions']['tokens']} tokens")
    if "soul_block" in out:
        print(f"Bot SOUL managed block: {out['soul_block']['bytes']} B, ~{out['soul_block']['tokens']} tokens (that bot only)")
    for runtime, entry in agents.items():
        if "missing" in entry:
            print(f"\n{runtime}: not installed at {entry['missing']}")
            continue
        start, stop = entry["events"]["SessionStart"], entry["events"]["Stop"]
        fixed = out["instructions"]["tokens"] + entry["skill_listing_tokens"] + start["injected_tokens"]
        print(f"\n### {runtime}\n")
        print(f"- skill listing: {entry['skills']} skills, ~{entry['skill_listing_tokens']} tokens")
        if entry.get("with_active_plan_failed_or_late_runs"):
            print(f"- WARNING active-plan scenario: {entry['with_active_plan_failed_or_late_runs']} run(s) failed or passed "
                  "the hook deadline; its numbers are not a clean sample")
        print(f"- SessionStart context injected: ~{start['injected_tokens']} tokens (a repository with an active "
              f"plan and this repository's context.md: ~{entry['with_active_plan_injected_tokens']})")
        print(f"- **fixed tokens per session (contract + skills + hook context): ~{fixed}**")
        for name, event in (("SessionStart", start), ("Stop", stop)):
            if event["parallel_failed_runs"] or event["parallel_over_deadline_runs"]:
                print(f"- WARNING {name}: {event['parallel_failed_runs']} parallel invocation(s) failed (non-zero exit, past "
                      f"{WATCHDOG_S} s, or blank when the hook must speak) with {event['concurrent_agents']} agent(s): the wall "
                      "times above include them")
            bad = [h for h in event["hooks"] if h["failed_runs"] or h["over_deadline_runs"] or h["empty_runs"]]
            for h in bad:
                print(f"- WARNING {name} hook '{h['hook']}': {h['failed_runs']} run(s) exited non-zero, "
                      f"{h['over_deadline_runs']} past {WATCHDOG_S} s (the watchdog answers at 11 s, so such a run may have lost its "
                      f"context), {h['empty_runs']} printed nothing while others did: this row is not a clean sample")
            print(f"- {name}: {event['processes_per_event']} process(es); each hook p50/p95 ms: "
                  + ", ".join(f"{h['p50_ms']}/{h['p95_ms']}" for h in event["hooks"])
                  + f"; event wall (parallel) p50 {event['wall_parallel_p50_ms']} ms, p95 {event['wall_parallel_p95_ms']} ms"
                  + f" with {event['concurrent_agents']} agent(s)")
        print("- hooks on tool calls (per call): " + (", ".join(f"{k}={v}" for k, v in entry["tool_call_events"].items()) or "none"))
    if args.json:
        Path(args.json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.json).write_bytes((json.dumps(out, indent=2) + "\n").encode("utf-8"))  # LF on every OS
    return 0


if __name__ == "__main__":
    sys.exit(main())
