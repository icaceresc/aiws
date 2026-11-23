# AIEWS v0.9.302 — lean, quiet and installable

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **candidate** on `release/0.9.302` (JP aiews-stable-2026-11-23). 0.9.302 keeps every 0.9.301 capability and changes how much AIEWS costs: fewer tokens per session, no more slow-hook warnings, a Smart Routing that spends the Human's plans on the cheapest setup that works, and an install path that does not depend on what is merged.

## What changes

- **The slow-hook warnings are gone.** Cause, measured: on Windows, Codex runs a hook as `powershell.exe -NoProfile -Command`, and 0.9.301 started a second `powershell.exe` inside it, with three hooks at session start and two at every turn end. With six Orca agents starting together, Codex SessionStart took 12.5 s against a 10 s timeout. Now there is **one hook process per event** (`hooks/aiews_hook.py`: project ensure, continuity core and Agent Memory, each failing open on its own) and `commandWindows` is a plain command. Same six agents: 1.5 s. Details and method: [evals/aiews-09302/measurements.md](../evals/aiews-09302/measurements.md).
- **Agent Memory never waits long and never loses a save.** A current store is opened without writing; a hook waits at most 3 s for the store lock and, if it cannot get it, leaves a line in `~/.aiews/memory/hook-skips.log` and skips; a `save` that cannot get the lock is queued in the repository's `.aiews-inbox/` and filed by the next hook, as sandboxed saves already were. The store schema is unchanged, so sessions still running 0.9.301 hooks share it safely. Session-start recall is smaller (5 recent memories, short excerpts, one CLI line instead of three); one `git status` replaces two git processes.
- **Fewer tokens, same rules.** Fixed context per session (Worker Core + Skill listing + hook context) goes from about 5,390 to about 4,500 tokens (-16.5%), for Claude Code and Codex alike; AIEWS adds no hook and no tokens on tool calls. The Worker Core is 7.5% shorter without removing a rule; `worker/core_fingerprints.json` knows the 0.9.301 Core, so setup updates it.
- **Smart Routing rewritten.** The default is the **cheapest sufficient setup**: Sonnet medium orchestrates, Codex or Claude implement by headroom, Haiku/Codex low do mechanical work, review is always another family. **Opus and the highest effort are for named high-risk cases only** (irreversible or data-risky work, A3 drafts, a capability failure after one correction). Load is spread across Claude, Codex and Antigravity by remaining headroom, with fallbacks. See [deployment/orca/smart-routing.md](../deployment/orca/smart-routing.md); the Skill reference stays provider-neutral and the Companion SOUL block points at it.
- **Install from any branch, "latest" defined.** [INSTALL.md](../INSTALL.md) now says how to get the latest version (new clone or existing clone, `main` or a named branch), that `python` must be on PATH (the hooks run it), and what to do when Codex sessions are open during an upgrade.
- **Measurement is part of the repo.** `tools/measure_overhead.py` measures fixed tokens and hook latency (alone and with N agents at once) for Claude Code and Codex, offline and read-only.

## Install or update (the work workstation)

Tell any agent, in any folder (it needs Git, Python 3.9+ as `python`, access to the private repository, and the agent signed in):

> Instalame AIEWS (aie-ws), la última versión. El repo es privado: https://github.com/icaceresc/aie-ws.git. Cloná en una carpeta nueva (por ejemplo `C:\Dev\aie-ws`), usá la rama `main`, leé su `INSTALL.md` y seguilo hasta el final. Preguntame solo lo que no puedas decidir.

While `main` is not at 0.9.302 (check with `git ls-remote --heads https://github.com/icaceresc/aie-ws.git`; or when asked to test the candidate), say "la rama `release/0.9.302`" instead of "la rama `main`". The agent follows INSTALL.md: get the latest version, `plan`, one question message (Orca bot, REPOINT consent, live checks), `install`, then hands over the list of steps only the Human can do: **in Codex type `/hooks` and trust the 2 `aiews-continuity` hooks in each Codex home**, trust the folder when Codex asks, restart open sessions. Git Credential Manager (or `gh auth login`) opens a browser sign-in on the first clone of the private repository; that is the Human's step.

From an existing 0.9.301 install: the same sentence, or `git fetch --tags && git switch main && git pull --ff-only`, then `python -B deployment/setup/aiews_setup.py install --orca-bot <name>|none`. Because the Codex hooks changed, the Human trusts them again with `/hooks` (2 hooks instead of 5). With Codex sessions open, wrap the install with `python -B tools/retain_previous_plugins.py -- <install command>` (INSTALL.md, "Upgrading while agent sessions are open"): Codex deletes the previous plugin version folder, the tool puts it back within milliseconds so open sessions keep working.

## Return to 0.9.301

`python -B deployment/setup/aiews_setup.py rollback --backup <id>` for every apply, in reverse order, exactly as `install` printed them (each with its `CODEX_HOME`), then `verify`. Agent Memory data is kept.

## Known limits

Those of [0.9.301](RELEASE-0.9.301.md) and [0.9.300](RELEASE-0.9.300.md) still apply. Latencies were measured on one busy Windows workstation; the exact text of the Human's warning was not observed, only its cause. Codex deletes the previous plugin version folder when it updates a plugin (observed), so sessions open during an upgrade need the retention tool (gaps of 9 and 4 ms measured on a real upgrade, not zero: a hook launched inside that instant would fail once). Smart Routing remains a heuristic: the quota rules (about a fifth of a window, headroom) are unmeasured defaults, and whether `agy models` Claude slugs draw on the Antigravity quota is UNKNOWN until observed.
