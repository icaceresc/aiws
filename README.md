<a href="README.md"><img src="docs/flags/gb.svg" width="24" alt="English"></a> English ·
<a href="README.es.md"><img src="docs/flags/py.svg" width="24" alt="Español"></a> [Español](README.es.md)

# AIWS (AI Work System)

Good practices in standard formats, plus checks that enforce some of them.
Formats: an `AGENTS.md`-style instruction file, the Agent Skills format, hooks.
Works with Claude Code, Codex and Antigravity.
[Orca](https://github.com/stablyai/orca) is an optional integration (`integrations/orca/`).

Version 0.10.1. MIT license.

## What it does

- **Instruction file.** One short file, installed as the global `AGENTS.md` / `CLAUDE.md` of each agent: `worker/aiws-worker.md`.
- **Guard.** Denies four kinds of shell command before they run: listing the environment, disabling a sandbox, skipping Git hooks, selecting processes by name. A heuristic, not a sandbox: `deployment/continuity/aiws-continuity/hooks/aiws_guard.py`.
- **Agent Memory.** One local store shared by the three agents: `.../hooks/aiws_memory.py`.
- **Project continuity.** At session start the agent receives the active plan in `project/plans/`; at turn end it is warned if plan and context disagree: `.../hooks/aiws_continuity.py`, `tools/check_plans.py`.
- **Evidence loop.** Re-runs trusted tests and recorded regression controls in a separate process: `deployment/evidence-loop/`.
- **Report check.** Compares what a report claims (files, commits, pull request) with Git and GitHub: `.../hooks/aiws_report.py`.
- **Installer.** Backs up what it changes and has a rollback: `deployment/setup/aiws_setup.py`.
- **CI.** `python -B tools/check_all.py` runs the repository checks; `.github/workflows/aiws-checks.yml` runs them on every pull request.

The eight domain skills (development, infrastructure, security, data, presentation) are in the separate repository [icaceresc/aiws-skills](https://github.com/icaceresc/aiws-skills).

## Install and uninstall

Needs Git, Python 3.9+ and one of the three agents, signed in.

```text
git clone https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiws_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot none
```

`plan` changes nothing. Or open an agent in the clone and say "Install AIWS".
In Codex, trust the hooks with `/hooks` afterwards.
Uninstall: `python -B deployment/setup/aiws_setup.py rollback`
(one call per install step, newest first; `install` prints them).
Details: [INSTALL.md](INSTALL.md).

## Measurements

Maintainer, one Windows PC, one user, 2026-12.
The raw data is not in this repository.

- **Guard:** 7 denials in 690 session starts (2026-11-28 to 2026-12-07): 4 `environment-exposure`, 2 `sandbox-disable`, 1 `hook-bypass`. Not classified as true or false positives.
- **Speed test, Codex** (0.10.1; Codex CLI 0.177.4, gpt-6-luna, medium effort): 3 small tasks, 12 runs, all passed. Median 47.9 s with AIWS, 45.2 s without (+6 % time, +16 % tokens). By task: code fix +33 % time, doc edit +21 %, data question −14 % (noisy). Without AIWS was faster in 5 of 6 pairs; sign test p about 0.22, not significant. In the arm without AIWS its plugins and hooks were disabled for that process only, so this measures only them. Detail: [v0.10.1 release](https://github.com/icaceresc/aiws/releases/tag/v0.10.1).
- **Hook latency** (synthetic, 15 runs per mode, new Python process): SessionStart 165-185 ms, Stop 210-236 ms, guard 68-72 ms per tool call.
- **Instruction file:** 52 lines, 6,883 bytes, about 1,700 tokens (bytes / 4, `tools/measure_overhead.py`), on 2026-12-11.
- **CI:** 1 failing run in 26 finished runs. The failure was correct: 20 broken links.

## Limits

- Tested by one user, on Windows only.
- What is delivered is not measured: there are no outcome metrics.
- Models do not become deterministic. The guard and the checks enforce a few rules; the rest is advice.
- The speed test is small (3 small tasks, Codex only) and inconclusive; it did not measure a full mission.
- The Orca integration is optional and was tested only by its author.
- Agent Memory depends on the model saving and using memories.

## More

[INSTALL.md](INSTALL.md) · [Hooks, memory, guard](deployment/continuity/README.md) · [Evidence loop](deployment/evidence-loop/README.md) · [Orca](integrations/README.md) · [Changelog](CHANGELOG.md)
