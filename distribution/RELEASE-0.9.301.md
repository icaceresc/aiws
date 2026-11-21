# AIEWS v0.9.301 — tell your agent to install it

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **candidate** (JP-AIEWS-09301); the Orchestrator marks it published at release. 0.9.301 keeps every 0.9.300 capability and adds one thing: any AIE member can clone AIEWS, tell their agent "Install AIEWS", and end with everything ready to work, including an Orca bot that works as their Strategic Companion.

## What changes

- **One `install` command.** `python -B deployment/setup/aiews_setup.py install [--orca-bot <name>|none] [--allow-repoint] [--root DIR] [--json]` plans, applies for every detected agent (Claude Code, Codex, Antigravity, OpenCode) in the system homes, applies Codex in each Orca-managed Codex home (`CODEX_HOME` set per home automatically), verifies every home structurally and ends with two lists. **Steps only you can do:** trust the renamed hooks with `/hooks` in each Codex home and run `install` again, trust the folder in Codex, restart sessions that were open, choose the Orca bot if not chosen, consent to a REPOINT (`--allow-repoint` covers exactly the folder each plan row shows; a source that moved since is blocked, not moved), and decide on any CONFLICT (left untouched). **How to check:** `verify` exits 0, and the rollback commands, newest first, each with its `CODEX_HOME`. It is idempotent, every apply has a backup, and `install --live` is refused (live checks keep `verify --live` and the member's consent). `plan`, `apply`, `verify` and `rollback` remain for step-by-step use.
- **`orca-companion` component.** The member always chooses which Orca bot becomes their Strategic Companion (`--orca-bot <name>`, never all bots, never a default; `none` skips it). Setup installs [`SOUL-block.md`](../deployment/orca/companion/SOUL-block.md) into `~/.orca/bots/<name>/SOUL.md` between versioned markers, updates it in place on a later install, adopts a block pasted by hand without markers (wrapped in place, not duplicated), and `rollback` removes exactly that block (or restores the hand-pasted text) and leaves the rest of `SOUL.md`. `verify` checks the block against the installed version. These are a `CONFLICT` and are never touched: an edited block, a malformed marker, a different unmarked Companion section, the official block pasted more than once, a name matching more than one bot folder. Setup backs up `SOUL.md` first and never touches `MEMORY.md`, `AGENTS.md`, `CLAUDE.md`, `bot.json` or the rest of `SOUL.md`. Orca has no native command to edit a bot's SOUL, so setup writes the file itself. See [deployment/orca/companion](../deployment/orca/companion/README.md).
- **Entry point for agents.** Root `AGENTS.md` (read by Codex, OpenCode and Antigravity) and `CLAUDE.md` tell an agent that, when asked to install, update, repair or verify AIEWS, it follows [INSTALL.md](../INSTALL.md). They do not change how agents develop in this repository. The repository is private: a member needs access first, then clones it.
- **Robustness.** A partial Codex apply (one that fails after the marketplace was added) now rolls back cleanly instead of leaving an unrecoverable state.
- **Autonomy test.** A fresh Codex agent installed AIEWS from a clone using only the repository's instructions, under an isolated `--root`: install exit 0, structural verify 20 PASS and 1 MANUAL (the human `/hooks` trust), the workstation unchanged. Where it hesitated, and what was fixed in the docs and the engine: [evals/aiews-09301/autonomy-test.md](../evals/aiews-09301/autonomy-test.md).

## Install or update

`git clone --branch v0.9.301 https://github.com/icaceresc/aie-ws.git` (or `git fetch --tags` and `git checkout v0.9.301` in an existing clone), open your agent in the folder and tell it **"Install AIEWS"**, or run `python -B deployment/setup/aiews_setup.py install` yourself. [INSTALL.md](../INSTALL.md) has the runbook. Start new agent sessions afterwards.

The release attaches `aiews-0.9.301-{antigravity,claude,codex,continuity,opencode}.zip`, `aiews-0.9.301-worker.md`, `SOURCE.json` and `SHA256SUMS`. The annotated tag identifies the source commit.

## Return to 0.9.300

Run `python -B deployment/setup/aiews_setup.py rollback --backup <id>` for **every** apply, in reverse order, exactly as `install` printed them (each with its `CODEX_HOME`), then `verify`. The Companion block rollback restores the previous segment of `SOUL.md` and leaves the rest as it is. To go further back to 0.9.203, follow [RELEASE-0.9.300.md](RELEASE-0.9.300.md#return-to-09203).

## Known limits

Those of [0.9.300](RELEASE-0.9.300.md) still apply: Agent Memory is experimental; Codex needs `/hooks` trust per Codex home; macOS and Linux agent sessions are not exercised; Smart Routing is a heuristic. Setup rechecks `SOUL.md` right before replacing it and refuses if it changed, but that check and the replacement are not atomic against a writer active at that instant: keep the chosen bot idle during the install. Likewise, while setup runs and between the plan you approved and the install, nothing else may re-register the `aiews-local` marketplace or change the chosen bot's folder, `bot.json` or `SOUL.md`: `--allow-repoint` covers the sources the install's own preflight plan shows (compare them with the plan you approved), and a concurrent change at the wrong instant can still move a re-pointed source, write a replaced bot or overwrite an edit made in that instant, after which rollback may refuse and leave `PENDING` for manual review. Orca facts were verified on Orca 1.4.265 and may change with it.

## Credits

Agent Memory was inspired by [Engram](https://github.com/Gentleman-Programming/engram) (MIT), persistent memory for AI coding agents with SQLite + FTS5. Inspiration only: AIEWS neither depends on Engram nor contains its code.
