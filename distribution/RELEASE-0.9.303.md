# AIEWS v0.9.303 — Antigravity as a verified third channel

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **published** (JP aiews-antigravity-2026-11-23). 0.9.303 changes no behavior of Claude Code or Codex (their tests are unchanged and green; only version stamps move).

## What changes

- **Antigravity is documented and verified as a channel of the same install.** The setup engine already installed the Worker Core (`~/.gemini/config/AGENTS.md`), the `aiews` plugin (ten Skills) and `aiews-continuity` (session-start recall, turn-end verification, Agent Memory) for `agy`; 0.9.303 verifies and documents it end to end: fresh isolated install, idempotent rerun, rollback and `verify --live` PASS with `agy` 1.5.14/1.5.15; a real session received the memory block from the hook; with `agy` absent the install skips it (`UNAVAILABLE`, `agy not found`) and Claude/Codex still PASS. In the session tested Antigravity needed **no trust step** (nothing like Codex's `/hooks` was observed; other `agy` versions may differ); restart open `agy` sessions.
- **Orca can run Antigravity workers.** `worker-start --agent antigravity --model gemini-3.8-flash-low` started and reported on this workstation (Orca 1.4.269). An earlier `runtimeNotInstalled` could not be reproduced; its cause is UNKNOWN (see [deployment/antigravity/README.md](../deployment/antigravity/README.md)). Smart Routing slugs were re-checked against `agy models`.
- [INSTALL.md](../INSTALL.md) gains an Antigravity section, so "instalame/actualizá AIEWS, la última versión" also sets it up where `agy` is installed.

## Install or update (the work workstation)

Same sentence as [0.9.302](RELEASE-0.9.302.md): *Instalame AIEWS (aie-ws), la última versión. El repo es privado: https://github.com/icaceresc/aie-ws.git. Cloná en una carpeta nueva, usá la rama `main`, leé su `INSTALL.md` y seguilo hasta el final.* From an existing clone: `git fetch --tags origin refs/heads/main:refs/remotes/origin/main`, `git switch -C main --no-track origin/main`, then `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none`. Human steps: `/hooks` in each Codex home (files changed again), restart open sessions (Antigravity included).

## Return to 0.9.302

`python -B deployment/setup/aiews_setup.py rollback --backup <id>` for every apply of this upgrade, in reverse order, each with the `CODEX_HOME` that `install` printed for it, then run `verify` from a checkout of `v0.9.302`.

## Known limits

Those of [0.9.302](RELEASE-0.9.302.md) still apply. Antigravity's `--mode`/`--sandbox` flags do not override a permissive global permission mode (observed earlier on 1.4.12); the live probe asks for no tool use. Whether `agy` Claude slugs draw on the Antigravity quota stays UNKNOWN.
