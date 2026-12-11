# Install AIWS — runbook for agents

Use this when a user asks you to install, update, repair or verify AI Work System (AIWS) ("Install AIWS",
"Instalame aiws, la última versión"; the former names AIEWS and aie-ws mean the same product). You are acting for the user on their own machine. Work from this checkout;
do not copy its files by hand. One engine does the work, and its core is one command:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install [--orca-bot <name>|none] [--allow-repoint] [--root DIR] [--json]
```

**Open Codex sessions.** Codex deletes the previous plugin version folder when it updates, and an open Codex session
keeps running the hook scripts from it. The wrapper (`tools/retain_previous_plugins.py --`) puts the folder back within
milliseconds and does nothing else; on a machine with no open Codex session, a fresh one for example, it just runs the
command. **Every `install` and `apply` command in this runbook is shown bare for readability and must be run through
the wrapper unless every Codex session is closed** (see [Upgrading while agent sessions are open](#upgrading-while-agent-sessions-are-open)).

If the user asks **only to verify**, do not install: go to [Verify-only requests](#verify-only-requests).
The step-by-step commands remain for the manual fallback:
`python -B deployment/setup/aiews_setup.py <detect|plan|apply|verify|rollback> [--json]`.
The engine needs Python 3.9+ and only the standard library. It builds the packages from this
checkout in a temporary directory and uses official CLIs for plugin installation; it writes only
AIWS-owned files, backs up everything it changes under `~/.aiews/backups/`, and never overwrites unknown
content.

## Quick path

### Step 0. Prerequisites

- **Python 3.9 or later, reachable as `python`.** The AIWS hooks run `python` at every session start and turn end,
  so `python --version` must work in a new terminal (on Windows the Microsoft Store alias does not count; the
  python.org installer has an "Add to PATH" option). If it is missing, tell the user and point to the official
  installer; on Windows the Worker Core can alternatively be installed with `deployment/windows/README.md`.
- **Access to the repository.** It is private: the member needs access first. Git over HTTPS needs a credential:
  on Windows, Git Credential Manager opens a browser sign-in at the first clone; with GitHub CLI, run `gh auth login`
  and then `gh auth setup-git` (login alone does not configure Git). Sign-in is the member's step. Then get the
  latest version into a folder of its own (see below) and work from it.
- **At least one supported agent**, installed and signed in (Claude Code, Codex or Antigravity).
  Signing in is always the user's step.

### Get the latest version (new machine or existing clone)

"The latest version" is the tip of `main`: the Skills, the Worker Core, the hooks and the setup engine all come
from the checkout, so a stale checkout installs a stale AIWS. Releases are annotated tags `vX.Y.Z` on `main`.

```text
git clone https://github.com/icaceresc/aiws.git <folder>        # new machine
cd <folder>
git fetch --tags origin refs/heads/main:refs/remotes/origin/main   # existing clone: start here
git switch -C main --no-track origin/main
git rev-parse HEAD
git rev-parse origin/main
python -c "import json; print(json.load(open('distribution/plugin.json'))['version'])"
```

Run these one per line (they also work in Windows PowerShell 5.1, which has no `&&`) and check each exit code.
The two hashes must be equal. `git switch -C` makes the local `main` exactly the fetched tip, so a stale or even a
locally advanced `main` cannot pass for the latest version, and it also works in a clone that was restricted to one
branch. It is meant for a clean clone: do not use it where `main` holds local work. The last line prints the version
you will install.

**History rewritten (2026-12-10).** To remove private data before the repository can go public, its history was
rewritten: commit ids and tags changed, and the previous repository is kept privately as `icaceresc/aiws-archivo`.
A clone made before that date cannot follow (`git fetch --tags` refuses to replace the old tags), so make a new clone
into a new folder with `git clone https://github.com/icaceresc/aiws.git <folder>` and install from it; leave the old
clone as it is. An installed AIWS does not depend on the clone's URL or folder, and Agent Memory keeps its scope
`git:github.com/icaceresc/aiws`.

The repository was renamed from `icaceresc/aie-ws` to `icaceresc/aiws` (2026-12-01). The old names now lead to the
archive, not to this repository, so use `https://github.com/icaceresc/aiws.git` (for an old clone, make a new clone
as above). Agent
Memory files memories under the remote, so move them once on that computer with
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py rescope --from git:github.com/icaceresc/aie-ws --to git:github.com/icaceresc/aiws --reason "repository renamed"`
(add `--dry-run` first to see the count; `rescope --undo <batch>` moves them back).

If the branch you need is already checked out in another worktree of the same repository (common for Orca-managed
repositories; `git switch` refuses it), work from that worktree after the same fetch, or use a separate clone.

If the member names a branch (for example a release candidate that is not merged yet), use these lines instead of
the `git fetch` and `git switch -C main` ones (the explicit refspec creates `origin/<branch>` even in a single-branch
clone, and `git switch -C` creates or resets the local branch to exactly that fetched tip; it is meant for a clean clone,
so do not use it where that branch holds local work):

```text
git fetch origin refs/heads/<branch>:refs/remotes/origin/<branch>
git switch -C <branch> --no-track origin/<branch>
git rev-parse HEAD
git rev-parse origin/<branch>
```

The last two hashes must be equal. Tell the member which branch and version you installed. Never install from a
detached or dirty checkout without saying so. On an existing clone with local changes, do not stash or reset
them: clone into a new folder instead.

### Step 1. Plan, then ask once

Run `python -B deployment/setup/aiews_setup.py plan` (add `--json` for a structured result). It changes
nothing: it reports the OS, the agents found, Orca, the existing AIWS installation (including a legacy
0.9.203-or-earlier `~/.aiws` one) and one state per component (see [Plan states](#plan-states)).
`plan` exits 2 whenever something is to be installed (`MISSING`, `UPDATE`, …): on a fresh machine that is
normal, not an error, so read the table instead of the exit code. Under `--root` (see
[Test profiles with `--root`](#test-profiles-with---root)) it creates the redirected home folders inside the
root, and nothing outside it. With more than one Codex home (Orca's managed account homes), `plan` prints one
plan per home: the system home first, then `## Plan for the Codex home …` for each other home (`--json`:
`plans`, one entry per home). When an earlier AIWS installed into OpenCode (removed in 0.9.400), `plan` ends with
`## Optional cleanup: removed channel OpenCode` (`--json`: `optional_cleanup`): the `~/.config/opencode` paths
`state.json` still records and any `opencode/` folder left in a channel. Neither `plan` nor `install` changes them;
mention them to the member as an optional cleanup by hand.

Summarize the plan in plain language, then ask in **one** message only the questions that apply:

1. **Which Orca bot becomes the member's Strategic Companion.** When Orca is installed, setup lists the
   member's bots (it uses `orca bot list`; if that fails, for example because Orca is not running, it reads
   the bot folders under `~/.orca/bots/` instead and says so). Without a choice the `orca-companion` row of
   the plan is `MANUAL`, which asks you to choose. Ask on **every** install where Orca has bots, even with a
   single bot: the choice changes how that bot works, and setup writes to a bot's `SOUL.md` only with an
   explicit `--orca-bot <name>` (without it, setup only inspects a bot that already has the block, and an
   outdated block is updated only with the flag too; see
   [The `orca-companion` component](#the-orca-companion-component)). The answer is a bot name, or `none`.
   Never pick for the user and never apply it to all bots by default. Ask the member to keep the chosen bot
   idle (no chat running) during the install.
2. **For each `REPOINT`, in any home's plan:** may AIWS move its own marketplace from the folder that row
   shows to the stable channel `~/.aiews/channels`? `--allow-repoint` covers exactly the folders the plans
   show; if a source moved after the plan, setup blocks that move and reports it, and nothing is moved. The
   previous folder is left untouched.
3. **May you run live checks?** They open one fresh headless session per agent and use a little quota.

Do not ask about anything the plan already resolves. Never ask for passwords, tokens or keys.

### Step 2. Install

Run the install through the retention wrapper, always. Codex deletes the previous plugin version folder when it
updates, and a Codex session that is open (Orca workers, a Codex terminal, the very session you are running in) keeps
running the hook scripts from that folder; the wrapper puts the folder back within milliseconds (see
[Upgrading while agent sessions are open](#upgrading-while-agent-sessions-are-open)). With no Codex session open, on
a fresh machine for example, it simply runs the install:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot <choice> [--allow-repoint]
```

Only when the member has closed every Codex session, or has no Codex, may the bare engine command (`python -B deployment/setup/aiews_setup.py install ...`, without the wrapper) be used instead.

Pass `--allow-repoint` only with the user's consent. Without Orca, or when the user chose no bot, pass
`--orca-bot none` (or omit the flag). `install` runs these stages and prints them as sections: the plan
(the same report as `plan`); `## Apply`, one line per apply (applied components, blocked ones, the backup id);
`## Verify (structural)`, a table per Codex home; `Result:`; `## Steps only you can do`; and
`## How to check`. It applies for every detected agent in the system homes, applies Codex in each
Orca-managed Codex home (`CODEX_HOME` is set per home automatically) and, only when another Codex home
exists, applies Codex in the system home again. It needs no `--yes`. Running it again is safe: an installed,
current component is skipped. Every apply has a backup. The Markdown report is also saved as
`~/.aiews/reports/<stamp>-install.md`. The exit code is 0 when every final state is `PASS`, `UNAVAILABLE`
or `MANUAL`, and 2 otherwise.

`install --live` is refused: live checks keep their own consent through `verify --live`.

The engine must be able to write the user's agent homes. If your own harness runs commands in a
restricted sandbox, request the user's approval to run `install` outside it; agent CLIs may otherwise
refuse (for example, Claude Code rejects a marketplace folder it "couldn't check"). If an apply fails,
`install` stops, leaves `~/.aiews/PENDING` and exits 1 after printing a `Recovery:` line with the exact
`rollback` command (backup id and `CODEX_HOME`) and then each `NEXT:` rollback. Report the error, run that
recovery, and only then try again.

### Step 3. Hand over to the member

Give the user the Markdown report and the two lists `install` printed, in plain language:

- **Steps only you can do:**
  - In a Codex session of **each** Codex home (the system one and each Orca-managed one), type `/hooks`
    and trust the renamed `aiews-continuity` hooks (Codex asks again after every update that changes the plugin's
    files, even if the hook command is the same: until then a hook shows `Failed`); then run `install` again.
  - Trust this folder in Codex when it asks.
  - Restart the agent sessions that were open during the install.
  - Choose the Orca bot, if it was not chosen yet.
  - Give consent for each `REPOINT`.
  - Any `CONFLICT`: setup left it untouched; the user decides what to do with it.
  - Other `MANUAL` items setup lists with their evidence (for example an Agent Memory conflict), and, for a
    Codex home blocked by something other than trust, setup's own note instead of the `/hooks` line.
- **How to check:** the `verify` commands `install` prints, one per Codex home with its `CODEX_HOME` (and
  with `--orca-bot <bot>` when a bot was chosen and `--root` when used); each exits 0 (structural; live
  checks only with `verify --live`). The rollbacks of this install follow, newest first, each with its
  `CODEX_HOME` (see [Report, undo and roll back](#report-undo-and-roll-back)).

If the user consented to live checks, run `python -B deployment/setup/aiews_setup.py verify --live --json`
(see [Verify for real](#verify-for-real)). Orca is AIWS's official home: its bots, orchestrators and
workers launch these same agents, so this installation is all they need (see
`integrations/orca/README.md`). If you are running inside Orca, you may additionally start one small,
reversible managed Worker per agent to show that it works as a managed Worker. Orca's own Skills and
permission settings are left as they are.

### Antigravity (`agy`)

`install` and `verify` handle Antigravity like the other agents when `agy` is found (on PATH, or in
`%LOCALAPPDATA%\agy\bin`); where it is not installed every Antigravity component is `UNAVAILABLE`, the message is
`agy not found`, and Claude Code and Codex are installed and verified as usual (the exit code is 0 when nothing else in setup fails). What it installs, all under
`~/.gemini/config/`: the Worker Core as the global `AGENTS.md` (an existing file with custom or unknown content is a `CONFLICT`,
never overwritten; a known earlier AIWS Core is updated), and the plugins `aiews` (the two Skills) and `aiews-continuity` (session-start recall and
turn-end verification and Agent Memory hooks) through `agy plugin install`. in the session tested Antigravity needed **no trust step** (no
`/hooks` equivalent was observed: its hooks ran in a fresh session right after `install`; another `agy` version may differ); restart open `agy`
sessions. `verify --live` runs one headless `agy -p ... --mode plan --sandbox` session and checks that it quotes the
Worker Core and lists the two Skills. Orca can launch it as a worker (`--agent antigravity --model <slug from
agy models>`); if Orca answers `runtimeNotInstalled`, confirm `agy --version` works in a new terminal and retry (the cause of one past occurrence is UNKNOWN): see `deployment/antigravity/README.md`.

### Upgrading while agent sessions are open

A session loads its hook command lines when it starts, so it keeps running the version it started with.
Claude Code keeps the previous plugin version folder in its cache (`~/.claude/plugins/cache/aiews-local/<plugin>/<old>`),
so open Claude sessions are safe. **Codex deletes the previous version folder** of the plugin it updates, in each
Codex home: an open Codex session would then run a hook script that no longer exists. When Codex sessions are open
(Orca workers, for example), wrap the install with the retention tool, which puts each old folder back by an
atomic rename a few milliseconds after Codex deletes it (measured on a real upgrade: gaps of 9 ms and 4 ms, not zero)
and keeps it:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

Use the member's chosen bot name instead of `none` when they chose one. It watches the system Codex home and Orca's managed account homes (`--codex-home DIR` to choose), writes only
into a folder that is already gone (a folder Codex left half deleted keeps its existing files untouched while the command runs, and gets back only the files it lost once the command has ended; until then it is incomplete), skips links and junctions, offers nothing for deletion when the command fails or no newer version appeared, and prints the retained folders: delete them when the sessions that were open
end. Closing the open Codex sessions before `install` is the alternative with no gap at all, and the Human's call.
Then the member trusts the new hooks with `/hooks` in each Codex home, as in Step 3.

## Plan states

| State | Meaning | What you do |
|---|---|---|
| `PASS` | Installed and equal to this release | Nothing |
| `MISSING` / `UPDATE` | Absent, or a known previous AIWS version | `install` handles it |
| `REPOINT` | An AIWS marketplace points elsewhere (for example a development checkout) | Ask the user (Step 1) |
| `CONFLICT` | User or unknown content, a plugin the user disabled, or an `orca-companion` case below | Never change it; explain and leave it to the user |
| `UNAVAILABLE` | The agent is not installed | Report it; install it only if the user asks (see below) |
| `UNKNOWN` | A CLI failed or answered unexpectedly | Report the evidence; do not retry blindly |

If the user explicitly asks you to add a missing agent, use only that product's official installer,
back up its existing configuration folder first, then run `plan` again. Sign-in is always the
user's step in their own terminal; never run commands that print credentials.

## The `orca-companion` component

When Orca is installed and the member names a bot (`--orca-bot <name>`), setup makes that bot a Strategic
Companion by installing [`SOUL-block.md`](integrations/orca/companion/SOUL-block.md) into
`~/.orca/bots/<name>/SOUL.md`, between these markers (Orca has no native command to edit a bot's SOUL,
so setup edits the file):

```text
<!-- BEGIN AIWS Strategic Companion <version> (managed by AIWS setup; edit outside these markers) -->
<!-- END AIWS Strategic Companion -->
```

A block written by 0.9.300–0.9.500 has the same markers with `AIEWS` in place of `AIWS`; setup still recognizes
that pair and replaces it in place with the new markers and block (a mixed pair counts as an edited marker).

- **Component ids.** Each bot setup evaluates is its own component, `orca-companion:<bot folder>`
  (for example `orca-companion:atlas`). A plain `orca-companion` row is used when there is no bot to
  evaluate: no Orca; `--orca-bot none` (`UNAVAILABLE`, "skipped by the member's choice"); Orca without
  bots; no choice yet (`MANUAL`); or a name that matches no bot (`CONFLICT`).
- **Selection.** Setup writes only with one explicit `--orca-bot <name>`. Without it, a bot that already has
  the block is only inspected (current: `PASS`; anything else: `MANUAL`, "run install with --orca-bot <name>
  to update it"). A name that matches more than one bot folder, or a CLI bot without a matching folder, is a
  `CONFLICT` and nothing is written. Keep the chosen bot idle during the install: setup rechecks `SOUL.md`
  right before replacing it and refuses if it changed.
- A later `install --orca-bot <name>` updates the block in place. A block pasted by hand without markers is
  adopted: it is wrapped in place, not duplicated.
- `rollback` removes exactly that block (or restores the hand-pasted text) and leaves the rest of
  `SOUL.md` as it is. `verify` checks that the block matches the installed version.
- These are a `CONFLICT` and are never touched: a block edited inside the markers; a malformed marker; an
  unmarked `## AIWS Strategic Companion` (or `## AIEWS Strategic Companion`) section that differs from the official block; and the official block
  pasted more than once without markers (also next to a marked one).
- Setup backs up `SOUL.md` first and never touches `MEMORY.md`, `AGENTS.md`, `CLAUDE.md`, `bot.json` or the
  rest of `SOUL.md`.
- `--orca-bot none` skips it. Profile and adoption by hand: [companion/README.md](integrations/orca/companion/README.md).

## What install does (manual fallback)

`install` runs steps 1, 2 and 6 of the sequence below for you (and applies Codex in the system home once
more, only when another Codex home exists); steps 3 to 5 are the member's, after which `install` runs again.
Use the separate commands only to do it step by step. Codex
keeps one home per account: the system `~/.codex` and, on a workstation with Orca, Orca's managed Codex
account home (under Orca's app data). The 0.9.203 Codex plugin is retired only after the user trusts the
renamed hooks with `/hooks` in each Codex home, so the order is:

1. `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py apply --yes [--allow-repoint] [--agents codex,claude,antigravity] --json` (system homes). It prints the backup id and the exact rollback command.
2. The same for Orca's Codex home, with `CODEX_HOME` set for this command only. PowerShell (the Windows
   form; setup prints it this way, restoring the previous value even on failure):

   ```text
   $prev = $env:CODEX_HOME; try { $env:CODEX_HOME = '<Orca managed Codex account home>'; python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py apply --agents codex --yes } finally { $env:CODEX_HOME = $prev }
   ```

   Bash (Git Bash, macOS, Linux):

   ```text
   CODEX_HOME='<Orca managed Codex account home>' python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py apply --agents codex --yes
   ```

   Codex and Orca sessions export their own `CODEX_HOME`, so when you run setup from inside one, set
   `CODEX_HOME` explicitly for the system home (`~/.codex`) too. The report prints `Acting on CODEX_HOME`
   with the home it used.
3. The Human types `/hooks` in a Codex session of **each** Codex home and trusts the renamed
   `aiews-continuity` hooks. Codex trust counts as effective only when the recorded hashes match the hooks' current content, the `aiews-continuity` files are present in that home's plugin cache, and `codex features list` shows `hooks` and `plugins` true there; 0.9.203 is retired in a home only then.
4. Run the step 2 command again in each home (with `CODEX_HOME` set explicitly, through the same retention wrapper).
   This retires the 0.9.203 Codex plugin in each home whose trust is effective.
5. Memory migrated automatically in step 1, but sessions of 0.9.203 that were still open may have saved
   memories since. After restarting them, run `python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py migrate --merge`.
   It adds the new memories. Changes that 0.9.203 made afterwards to memories already copied are never merged:
   they become conflicts (`status` shows `conflicts`; setup reports the `memory` component as `MANUAL`). Review
   each with `show`, then close it with `migrate --accept <id>... --reason <why>`.
6. `python -B deployment/setup/aiews_setup.py verify`.

Until step 4, `verify` reports `trust:codex` as `MANUAL` (it checks the hook declaration and plugin
bundle hashes against Codex's approval in each home) and `split-brain` as `FAIL` for Codex
only: expected. Without Orca (one Codex home) the same order applies with only the system home.

## Verify for real

```text
python -B deployment/setup/aiews_setup.py verify --json            # structural: installed bytes
python -B deployment/setup/aiews_setup.py verify --live --json     # fresh sessions, with consent
```

A live `PASS` means the headless command exited successfully and its stdout contained the requested
two-line answer with the exact A2 gate phrase and all ten canonical Skill IDs. Unrecognized output
formats are `UNKNOWN`; stderr is diagnostic, not answer evidence. The prompt asks the agent not to use tools or read files,
but this check does not inspect tool events to prove compliance. Report `FAIL`, `PARTIAL` or
`UNKNOWN` honestly; the report records checks and counts, not the quoted instruction text.
Do not claim loading from file presence alone.

## Verify-only requests

When the user asks only to verify, never run `install`. Run `python -B deployment/setup/aiews_setup.py verify`
(add `--orca-bot <bot>` if they have a Companion bot, so that bot is evaluated, and `--root <dir>` for a test
profile). With Orca there is one Codex home per account: run it per Codex home with that home's
`CODEX_HOME` (the same commands `install` prints under "How to check"). Report the result as it is; add
`verify --live` only with the user's consent.

## Report, undo and roll back

Tell the user what is installed and verified, what is unavailable or needs their action (conflicts,
the Codex `/hooks` trust), and how to undo:

```text
python -B deployment/setup/aiews_setup.py rollback [--backup <id>]
```

To return to 0.9.203, roll back **every** apply, one `rollback --backup <id>` each, in reverse order,
all of them (all-or-nothing), then run `verify`. A backup records the `CODEX_HOME` of its apply and
refuses another: roll back the Orca-home apply with the same `CODEX_HOME`. Rolling back an install over
0.9.203 first reinstalls 0.9.203 from the untouched `~/.aiws` channels, then removes AIWS; the new
`~/.aiews` memory store is kept. After a full rollback, `verify` reports the 0.9.203 installation again. Setup refuses an out-of-order rollback and prints a `NEXT` line with the
next backup and its `CODEX_HOME`. Reinstalling from a v0.9.203 checkout does not revert 0.9.300: that
installer manages only `aiws-local`, so both plugin sets would stay active.

Known limits of the rollback and migration: During the multi-home reverse rollback sequence, an intermediate step leaves the other Codex home listing AIWS without its cache until the full sequence ends: run every step. `migrate --merge` divergence detection does not cover a store that was not created by migration, nor an import-replace of the legacy store from an older snapshot.

Rollback first checks everything and changes nothing if an agent or AIWS file differs from what
the install left (reported as `SKIPPED`). Otherwise it returns each agent to its recorded pre-install
state through the agent's own CLI, restores AIWS files and verifies the result. Agent settings files
are never written back wholesale, so unrelated user changes survive; pre-install copies are listed
as `REFERENCE` for manual recovery. Ask the user to start new agent sessions afterwards.

Recovery boundary: do not use the agents or edit their settings while `apply` or `rollback` runs.
In particular, pause other writers to native instruction files during `apply`: AIWS rechecks
the diagnosed file immediately before an update, but that check and replacement are not atomic,
so a concurrent edit in the remaining interval may still be overwritten. Backups support review
and recovery; backup copies are checked during creation and before restoration, and rollback
refuses a mismatched copy before changing the destination. These checks are not atomic against
concurrent path, symlink or backup substitution; keep other writers stopped, preserve later edits
and inspect any rollback refusal and its named backup copy before retrying.
While `plan`, `install`, `apply` or `rollback` run, and between the plan the member approved and the
`install`, nothing else may re-register the `aiews-local` marketplace or change the chosen bot's folder,
`bot.json` or `SOUL.md`. `--allow-repoint` covers the sources `install` shows in its own preflight plan, so
compare them with the plan the member approved. A concurrent change at the wrong instant can still move a
re-pointed source, write to a replaced bot or overwrite an edit made in that instant, and rollback may then
refuse and leave `PENDING` for manual review.
If either fails or is interrupted, `~/.aiews/PENDING` blocks new installs; running `rollback` again
rechecks the real current state. Restoration first copies and verifies a staging item alongside
the destination; if copying fails, the current destination and backup remain available for a
retry. Replacing directories needs a separate rename of the current directory, so a crash or a
failed reversal can leave it in the sibling `.name.restore-*/previous` path; preserve it and
the backup and compare them before manual recovery. A reported cleanup failure names its retained
path, which subsequent rollback reports as `REFERENCE` when the record could be saved; inspect it
before any manual cleanup, since it may contain an incomplete previous destination or staged data.
If a crash, external edit or agent CLI change
leaves a state that rollback cannot prove, it refuses rather than guess and reports what to review.
These operations do not provide a general atomicity or durability guarantee against concurrent
changes, process termination or system failure.

## Installation boundaries and older identifiers

The Antigravity archive targets a selected project's `.agents/skills/` directory. Review both
project and global sources for precedence and duplicates. AIWS packages do not declare runtime aliases
for the old Skill IDs: update old explicit invocations and path links to the new canonical IDs.
Plugin cache upgrade and actual runtime discovery remain dependent on the relevant CLI.

The replacements are `ai-work-system-orchestrator` → `aiews-orchestration`,
`model-development` → `data-science`, and `semantic-data-dictionary` → `data-dictionary`.
The earlier candidate IDs `development`, `infrastructure`, and `cybersecurity` became
`aiews-development`, `aiews-infrastructure`, and `aiews-cybersecurity`. Those domain Skills and `data-*`,
`presentation-design` are no longer part of AIWS: they live in the optional package
[aiws-skills](https://github.com/icaceresc/aiws-skills) (`aiws-development`, `aiws-infrastructure`, `aiws-cybersecurity`),
which you copy into your agent's skills directory if you want them. A reinstall of AIWS removes them from the `aiews` plugin.

**0.9.300 renamed AIWS to AIEWS.** The Skills `aiws-*` are now `aiews-*`, the plugins `ai-work-system`
and `aiws-continuity` are now `aiews` and `aiews-continuity` in the `aiews-local` marketplace, and the
runtime home `~/.aiws` is now `~/.aiews` (`AIEWS_HOME` sets it; `AIWS_HOME` now only names the 0.9.203 home, which is read and never written).
Running `apply` on a machine with 0.9.203 or earlier copies the Agent Memory store once (automatic,
verified by integrity, counts and hash, safe against concurrent sessions), installs the renamed plugins
and only then retires the legacy ones, so no agent is left without hooks; `~/.aiws` is left untouched.
`verify` reports a `split-brain` component that fails while any configuration still points a legacy
hook at `~/.aiws/memory`; a 0.9.203 Claude plugin the user disabled is noted separately (it runs nothing).
Nothing AIWS does ever writes to `~/.aiws`, including through links or junctions inside `~/.aiews`. Have the user trust the renamed Codex hooks with `/hooks` in each Codex home. The ChatGPT channel
no longer exists; Codex has its own plugin.

**0.9.501 returns to the name AI Work System (AIWS).** Only the name people read changes. The Skills `aiews-*`, the
plugins `aiews` and `aiews-continuity`, the `aiews-local` marketplace, the scripts `aiews_*.py`, the `AIEWS_*`
variables and the data home `~/.aiews` keep their spelling, so an AIEWS 0.9.300–0.9.500 installation updates in place
with `install` and needs no data migration; `~/.aiws` stays the read-only AIWS 0.9.2 home (and `AIWS_HOME` keeps naming
it). Which state is active is decided from verified signals, never from dates: the data home is `AIEWS_HOME` or
`~/.aiews`; a home with setup's `state.json` is accepted, and one without it only when every top-level entry is one
setup or the hooks write (`backups`, `reports`, `releases`, `channels`, `memory`, `events`, `guard`, `live-loop`…):
otherwise `install` and `apply` stop before any write, and `verify` prints its results but saves no report there; the
agents' configuration shows which plugins and hooks run (`legacy:*` and `split-brain` rows); the Agent Memory store
records whether and when it copied the 0.9.2 store, and a 0.9.2 memory changed after that copy stops as `MANUAL`
without writing either store. Rollback stays `aiews_setup.py rollback --backup <id>` per apply, in reverse order.

The Windows bootstrap and Python setup are distinct installation paths. For Worker comparison,
the Windows bootstrap normalizes lone CR and trailing newlines as well as CRLF and leading BOMs;
Python normalizes CRLF and one leading BOM only, so the same file may have different states.
Windows recognizes its allowlisted 0.8.3 and 0.9.203 normalized fingerprints for an explicit `-UpdateCore`;
Python uses `worker/core_fingerprints.json` and unchanged setup-owned files. Unknown content is
preserved by both. For Codex, Windows bootstrap registers the checkout's `dist/codex` marketplace;
Python setup uses the AIWS channel under `~/.aiews/channels/codex`. When `aiews-local` already
points to the other location, inspect ownership; Python reports `REPOINT` and requires consent,
while the Windows plugin installation path refuses a different marketplace root for manual
reconciliation. A successful Windows plugin-state check alone does not establish that root.

## Project Persistence (0.9.201)

Setup also installs `aiews-continuity`, a separate hook plugin from the same `aiews-local` channels
(`continuity:*` components). At session start it gives the agent the repository's active
`project/plans/` mission; at turn end it warns once about inconsistent project control. Its hooks
only read; they never write, close or approve a plan. Codex runs the hooks only after the user
reviews and trusts them with `/hooks` in each Codex home after install and again after every release
that changes the plugin bundle.

- Initialize a repository (idempotent, never overwrites): `python -B deployment/setup/aiews_setup.py init --repo <path>`.
  Check one: `python -B deployment/setup/aiews_setup.py check --repo <path>`.
- Disable without uninstalling: `AIEWS_CONTINUITY=off` in the agent's environment, or the agent's own
  plugin disable (`claude plugin disable aiews-continuity@aiews-local`, `agy plugin disable aiews-continuity`;
  Codex: leave its hooks untrusted in `/hooks`). Setup reports a disabled plugin as CONFLICT and never
  re-enables it.
- Remove everything installed by an apply: `rollback --backup <recorded-id>`.

See `deployment/continuity/README.md` for runtime details and limits.

## Agent Memory (0.9.202, experimental)

The same `aiews-continuity` plugin carries AIWS Agent Memory: one local SQLite store per workstation
(`~/.aiews/memory/memory.db`) that Claude Code, Codex and Antigravity share. At session start the agent
receives this project's most recent memories as data; at turn end, once per session and only after the
repository changed, it is reminded to save reusable learnings. Agents may merge duplicates and forget
obsolete memories themselves (logged, snapshotted, `restore` undoes it); only the Human can `purge`.
It also completes `project/context.md` or `project/plans/` in a repository that already has one of them.

- Status, review and the CLI: `python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py status|review|search ...`
  (or ask the agent: "review the memory").
- Codex: trust the hooks with `/hooks` in every Codex home in use after install and after every release
  that changes the plugin bundle. Orca-launched Codex uses Orca's
  managed account home, so open a Codex terminal in Orca and run `/hooks` there too.
- Upgrade from 0.9.203: the first run copies `~/.aiws/memory` to `~/.aiews/memory` once; the legacy store
  is never modified, and a store already published is never replaced. Sessions of 0.9.203 that were still open
  may save memories afterwards: after restarting them, run `aiews_memory.py migrate --merge`. It adds the new memories. Changes that 0.9.203 made afterwards to memories already copied are never merged: they become conflicts (`status` shows `conflicts`; setup reports the `memory` component as `MANUAL`). Review each with `show`, then close it with `migrate --accept <id>... --reason <why>` (what the new store holds stands).
  `AIEWS_HOME` or `AIEWS_MEMORY_DB` pointing inside `~/.aiws` (also through a junction or link) is refused: that
  home is only read.
- Repository rename: `aiews_memory.py rescope --from git:github.com/<owner>/<old> --to git:github.com/<owner>/<new> --reason <why> --origin <agent> [--dry-run]`
  moves a scope; `--dry-run` is read-only and needs an existing store. `rescope --undo <batch> --reason <why>`
  moves back only the memories whose batch is still the latest move: undo later batches first.
- Pause: `aiews_memory.py disable` (persistent; `enable` undoes it) or `AIEWS_MEMORY=off`. A `DISABLED` marker
  left by 0.9.203 keeps AIWS paused too, even when `~/.aiews/memory` already exists, until an explicit
  `enable` (which writes an `ENABLED` marker); `disable` pauses it again. Memories are kept.
- Move to another computer: `export --out <file>` there, copy the file and its `.json` manifest, then
  `import <file>` (or `import <file> --merge`, which adds the missing memories by UID; a plain import replaces the store). Never sync the live `memory.db` through Git, OneDrive or a share.
- Back to an earlier release: see `distribution/RELEASE-0.9.300.md` (0.9.203), `distribution/RELEASE-0.9.203.md` (0.9.202) and `distribution/RELEASE-0.9.202.md` (0.9.201).

## Never

- Overwrite, merge or delete user content, other plugins, Skills or settings.
- Install agent products or Orca unless the user asked; log in for the user; change permission modes.
- Choose the Orca bot for the user, or edit any bot file other than the marked block in its `SOUL.md`.
- Read credential stores, or print instruction files' contents into chat.
- Delete the legacy `~/.aiws` folder: setup keeps it untouched, and removing it is the user's decision.

## Test profiles with `--root`

`--root <dir>` redirects the setup engine's own home paths and sets HOME, USERPROFILE, AIEWS_HOME, AIWS_HOME
(the legacy home, empty under the root), CODEX_HOME and CLAUDE_CONFIG_DIR for child processes; setup's own
files, backups and reports then live under the root. It is **not a sandbox**: other variables, including
APPDATA, LOCALAPPDATA and XDG paths, remain inherited; executable discovery uses the real environment, and
native CLIs may access other locations, caches or credentials. The JSON field `isolated_root` identifies the
redirected root for compatibility; its name does not mean the native CLI is isolated.

- **When the member asks for an install under `--root`** (a test profile they set up), do it: run
  `install --root <dir>` (and `plan --root <dir>` first) as instructed, with the other flags the same way.
  Tell them what `--root` redirects and what it does not (above); whether that is isolation enough is their
  decision, not yours. Never run `--live` checks under `--root`.
- **Without such a request, never use `--root` for a real install.**
- For agent-free checks, use the mocked temporary fixtures in `deployment/setup/test_aiews_setup.py`; a
  trial of real CLIs needs an independently isolated environment.
