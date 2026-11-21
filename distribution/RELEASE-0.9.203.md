# AIEWS v0.9.203 — Software Garden (polish)

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, without bureaucracy · Excellence, without perfectionism · Autonomy, without irresponsibility.*

0.9.203 is a patch release: the same 0.9.202 capabilities (Project Persistence, experimental Agent Memory, Evidence Loop), polished. Nothing functional is removed or redesigned. Status: **candidate**, published only with the Human's GO (JP-AIEWS-09203). The technical identifier stays `ai-work-system`.

## What changes

- **Evidence Loop on Windows.** The suite failed intermittently on Windows because a just-exited child can hold its run directory for a moment (`PermissionError`, `WinError 32`); the verifier's scratch cleanup then raised and a valid verdict became a verifier error (exit 2). Cleanup now retries for about three seconds (`aiews_verify/execute.py`, verifier `0.9.203`; verdict rules, receipts and the JP-12 results are unchanged, so the package digest changes from `2e2f98b0…6177` to `3ae984c7…1999`). A unit test pins the retry, and CI now runs the Evidence Loop suite on Windows too.
- **Project control.** `project/context.md` no longer describes 0.9.202 as an unpublished candidate.
- **Version.** Plugins, continuity plugin and README install commands point to `0.9.203`.

Agent Memory, Project Persistence, the setup engine and the Skills are unchanged.

## Install or update

`git clone --branch v0.9.203 https://github.com/icaceresc/ai-work-system.git`, then `python -B deployment/setup/aiws_setup.py plan`, `apply --yes` and `verify`. Start new agent sessions afterwards. Codex: open `/hooks` in each Codex home in use and trust the `aiws-continuity` hooks if it asks again.

The release attaches `ai-work-system-0.9.203-{antigravity,claude,continuity,openai,opencode}.zip`, `ai-work-system-0.9.203-worker.md`, `SOURCE.json` and `SHA256SUMS`, the same layout as v0.9.202. The annotated tag identifies the source commit.

## Return to 0.9.202

- **Undo the installation:** `python -B deployment/setup/aiws_setup.py rollback` restores the state before the latest apply (once per apply).
- **Or reinstall 0.9.202 over it:** `git checkout v0.9.202`, then `python -B deployment/setup/aiws_setup.py apply --yes`. The memory store in `~/.aiws/memory/` is shared by both versions.

## Known limits

The 0.9.202 limits still apply (see `distribution/RELEASE-0.9.202.md`): Agent Memory is experimental; Codex needs `/hooks` trust per Codex home; macOS and Linux agent sessions are not exercised.
