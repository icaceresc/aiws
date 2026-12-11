# AIWS v0.9.501 — AI Work System again, current Smart Routing

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **released** as [v0.9.501](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.501) (2026-11-30 UTC),
integrated into `main` from PR #54 and tagged under the Human's GO (Orca item #113, JP AIWS 0.9.501). The
release-closure check of this version requires this line to say released once the tag exists.

A patch release on top of [v0.9.500](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.500). The product takes back
its name, **AI Work System (AIWS)**, and Smart Routing follows the models each installed agent offers today. The
controls of 0.9.500 are the same.

## What changes

1. **The name AI Work System (AIWS)** everywhere a person reads it: plugin descriptions and author, hook messages and
   status lines, the setup report, the Worker Core heading, the Skills text, the Strategic Companion block in the
   chosen bot's `SOUL.md`, the READMEs and the runbook. AIEWS was the name from 0.9.300 to 0.9.500.
2. **Identifiers and data stay where they are**, so an update needs no migration: the plugins `aiews` and
   `aiews-continuity` in the `aiews-local` marketplace, the Skills `aiews-*`, the scripts `aiews_*.py`, the
   variables `AIEWS_*`, and the data home `~/.aiews` (backups, memory, events, reports). `~/.aiws` stays the
   read-only home of AIWS 0.9.2 (0.9.201–0.9.203) and `AIWS_HOME` keeps naming it. Moving the data home onto `~/.aiws`
   would put live data beside the backups kept there and change no result, so it was not done.
3. **SOUL block markers** now read `BEGIN AIWS Strategic Companion` / `END AIWS Strategic Companion`. Setup still
   recognizes the `AIEWS` pair written by 0.9.300–0.9.500 and replaces it in place; a mixed or edited pair is a
   `CONFLICT` and is left untouched; rollback restores the exact previous bytes. Nothing outside the markers changes.
4. **Smart Routing from the real catalogs** ([table](../integrations/orca/smart-routing.md),
   [evidence](../evals/aiws-09501/routing.md)). Observed on 2026-11-30 in Claude Code 2.1.332, Codex CLI 0.172.0 and
   Antigravity 1.5.20: Claude Haiku for mechanical work, Sonnet for configuration and ordinary reasoning, Opus only for
   named high-risk cases and demanding coordination, Fable 5.2 as a selective consultant with its own weekly window;
   Codex `gpt-6.2-sol` for implementation and review, `gpt-6.2-astra` for the hardest and high-risk cases,
   `gpt-6-luna` for high-volume mechanical work, `gpt-6.1-terra` for visual checks, images with Codex's `image_gen`;
   Antigravity Hydrogen for reading and drafts, Neon for synthesis, Carbon on evidence. Argon, Gemini 3.8 Flash and
   GPT-OSS (retirement on 2026-11-30 announced by Google; Argon and Flash still answered that day) and the retiring Codex 5.6 models are not routed. Headroom is read,
   not guessed: `orca account list --json` (Claude, Fable, Codex) and `agy -p /usage` (Antigravity); Antigravity's
   image capacity is UNKNOWN. `evals/aiws-09501/check_routing.py` checks the table against the catalog snapshot.
5. **More install tests** ([evidence](../evals/aiws-09501/install.md)): the coexistence of `~/.aiews` and `~/.aiws`
   (clean, only one, both with different data, an unmanaged home), a repeated install with one hook installation per
   agent and Codex home, an upgrade from 0.9.500 that fails and rolls back, and the SOUL marker cases.

## Install or update

Ask your agent *"Install AIWS"* (or, as before, *"instalame aie-ws, la última versión"*): it follows
[INSTALL.md](../INSTALL.md). By hand, in a clone of `icaceresc/aie-ws` whose `main` holds no local work (check first:
`git status` shows a clean tree and `git log origin/main..main` prints nothing after the fetch; otherwise clone into a
new folder instead, as INSTALL.md says), one command per line:

```text
git fetch --tags origin refs/heads/main:refs/remotes/origin/main
git status --short
git log --oneline origin/main..main
git switch -C main --no-track origin/main
git rev-parse HEAD
git rev-parse origin/main
python -c "import json; print(json.load(open('distribution/plugin.json'))['version'])"
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`git status --short` and `git log` must print nothing (stop otherwise), the two hashes must be equal and the version
must print `0.9.501`. In `install`, replace `none` with your Orca bot's name to make it your Head of Engineering, and
add `--allow-repoint` only if `plan` showed a `REPOINT` row and you agree to move that marketplace. `install` sets up
every detected agent, and Codex in every Codex home (the system one and Orca's), and ends with the steps only you can
do and the commands to check them.

**Human steps after installing:**
- Codex: `/hooks` in every Codex home (the system one and each Orca-managed account), to trust the changed
  `aiews-continuity` hooks. This step comes back after every update that changes a plugin file, and this one does.
- Then check each Codex home with the `verify` command `install` printed for it (it sets that home's `CODEX_HOME`):
  `trust:codex` must be PASS in every one; a plain `verify` checks only the Codex home of the terminal it runs in.
- Restart open agent sessions (Antigravity included).

## Return to 0.9.500

`python -B deployment/setup/aiews_setup.py rollback --backup <id>` for every apply of this upgrade, in reverse
order, each with the `CODEX_HOME` that `install` printed for it, then `verify` from a checkout of `v0.9.500`. The
SOUL block goes back to its 0.9.500 bytes and markers.

## Known limits

Those of 0.9.500 still apply, plus:
- The model catalogs and quotas are a dated snapshot of one machine and its accounts; another account can see other
  models. Smart Routing stays a heuristic: optimality, savings and relative prices are unmeasured.
- Antigravity's image tool was out of capacity when probed and its quota is not shown by `/usage`: routed to Codex
  until a probe answers.
- Old names stay in history (release notes, plans, evidence) and in the identifiers listed above.
