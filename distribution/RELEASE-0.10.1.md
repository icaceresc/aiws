# AIWS v0.10.1 — first beta findings

Status: **candidate**. This PR carries the version and the notes; the tag `v0.10.1` and the GitHub release are not
created yet. They follow the Human's acceptance. When the tag exists, this line must say released (the release-closure
check of `aiws-continuity` requires it) and `project/context.md` must name 0.10.1 as the adopted version.

What changed and why is in the [CHANGELOG](../CHANGELOG.md#0101-first-beta-findings); 0.10.0 was never tagged, so its
[note](RELEASE-0.10.0.md) still applies to anyone coming from 0.9.

## What an update from 0.10.0 needs

1. Update the checkout (`git pull`) and run the one command of [INSTALL.md](../INSTALL.md); `plan` first.
2. The `aiws-continuity` plugin's version changes, so Codex asks for `/hooks` trust again, in the Codex home in use
   (the account Orca selects, or the system home). `verify` names that home; an inactive home is listed as not urgent.
3. The Head of Engineering block in a bot's `SOUL.md` is replaced only when the member names the bot (`--orca-bot`);
   `--orca-bot none` leaves every bot untouched.
4. Restart the agent sessions that were open: only new sessions load the new hooks.

Going back: `aiws_setup.py rollback --backup <id>` with the id `install` printed (in reverse order, each with its
`CODEX_HOME`), and `git switch` to the previous commit of the checkout.
