# AIWS v0.10.1 — first beta findings

Status: **released** as [v0.10.1](https://github.com/icaceresc/aiws/releases/tag/v0.10.1) (tag `v0.10.1`, commit `af9ec71`).

What changed and why is in the [CHANGELOG](../CHANGELOG.md#0101-first-beta-findings); 0.10.0 is tagged with no separate
release, and its [note](RELEASE-0.10.0.md) still applies to anyone coming from 0.9.

## What an update from 0.10.0 needs

1. Update the checkout (`git pull`) and run the one command of [INSTALL.md](../INSTALL.md); `plan` first.
2. The `aiws-continuity` plugin's version changes, so Codex asks for `/hooks` trust again, in the Codex home in use
   (the account Orca selects, or the system home). `verify` names that home; an inactive home is listed as not urgent.
3. The Head of Engineering block in a bot's `SOUL.md` is replaced only when the member names the bot (`--orca-bot`);
   `--orca-bot none` leaves every bot untouched.
4. Restart the agent sessions that were open: only new sessions load the new hooks.

Going back: `aiws_setup.py rollback --backup <id>` with the id `install` printed (in reverse order, each with its
`CODEX_HOME`), and `git switch` to the previous commit of the checkout.
