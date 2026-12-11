# AIWS v0.10.0 — half the size, one name, standard words

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

Status: **candidate**. This PR carries the version and the notes; the tag `v0.10.0` and the GitHub release are not
created yet. They follow the Human's acceptance, with the measurement in hand. When the tag exists, this line must say
released (the release-closure check of `aiws-continuity` requires it) and `project/context.md` must name 0.10.0 as the
adopted version.

The facts, figures before and after, and the pull requests are in the [CHANGELOG](../CHANGELOG.md#0100-half-the-size-one-name-standard-words); this note adds what an installer needs to know.

## What an update needs

1. **Setup is a clean install.** An AIEWS home (`~/.aiews`, or the folder in `AIEWS_HOME`) or an AIWS 0.9.2 home
   (`~/.aiws` with a state older than 0.9.300) stops `plan`, `detect`, `verify`, `apply` and `install` with a pointer to
   [docs/upgrade-from-0.9.md](../docs/upgrade-from-0.9.md), the by-hand steps. `rollback`, `init` and `check` still run.
2. **Everything is called `aiws`:** plugins `aiws` and `aiws-continuity` in the `aiws-local` marketplace, Skills
   `aiws-*`, scripts `aiws_*.py`, variables `AIWS_*`, data home `~/.aiws`.
3. **The eight domain Skills are no longer here:** they are in [aiws-skills](https://github.com/icaceresc/aiws-skills).
   Orca material is under `integrations/orca/`.
4. **Agent Memory moves by backup:** `aiws_memory.py export --out <file>` in the old install, then
   `import <file>` in the new one; it reads AIWS and AIEWS backup formats.

## Packages

`distribution/plugin.json` names 0.10.0, and the builders (`tools/build_claude_plugin.py`, `tools/build_codex_plugin.py`,
`tools/build_antigravity_distribution.py`, `tools/build_continuity_plugin.py`) read the version from it, so the setup
report header and every package manifest say 0.10.0. `tools/verify_plugin_packages.py` checks them.

## Not in this release

Phase 4 (code redesign) and the speed measurement of the installed 0.10.0, which runs after the real install.
