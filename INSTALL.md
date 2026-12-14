# Install AIWS: runbook for agents

Use this when a user asks you to install, update, repair or verify AI Work System (AIWS) ("Install AIWS").
The former name AIEWS (releases 0.9.300 to 0.9.501) is the same product. You act for the user on their own machine.
Work from this checkout; do not copy its files by hand. One engine does the work, and its core is one command:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install [--orca-bot <name>|none] [--allow-repoint] [--root DIR] [--json]
```

**Open Codex sessions.** Codex deletes the previous plugin version folder when it updates, and an open Codex session
keeps running its hook scripts from that folder. The wrapper (`tools/retain_previous_plugins.py --`) puts the folder
back within milliseconds and does nothing else; with no open Codex session it just runs the command.
Every `install` and `apply` command below is shown bare and must go through the wrapper unless every Codex session is
closed (see [Upgrading while agent sessions are open](#upgrading-while-agent-sessions-are-open)).

If the user asks **only to verify**, do not install: see [Verify-only requests](#verify-only-requests).
Step by step, the engine also has `python -B deployment/setup/aiws_setup.py <detect|plan|apply|verify|rollback|init|check> [--json]`.
It needs Python 3.9+ and only the standard library. It builds the packages from this checkout in a temporary
directory, uses the official agent CLIs to install plugins, writes only AIWS-owned files, backs up everything it
changes under `~/.aiws/backups/` and never overwrites unknown content.

## Quick path

### Step 0. Prerequisites

- **Python 3.9 or later, reachable as `python`.** The hooks run `python` at every session start and turn end, so
  `python --version` must work in a new terminal (on Windows the Microsoft Store alias does not count; the python.org
  installer has an "Add to PATH" option). If it is missing, tell the user and point to the official installer.
  On Windows the instruction file can alternatively be installed with `deployment/windows/README.md`.
- **Git.** The repository is public: `git clone https://github.com/icaceresc/aiws.git` needs no sign-in.
- **At least one supported agent**, installed and signed in (Claude Code, Codex or Antigravity). Signing in is the
  user's step.

### Get the latest version (new machine or existing clone)

"The latest version" is the tip of `main`: the Skills, the instruction file, the hooks and the setup engine all come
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
The two hashes must be equal. `git switch -C` makes the local `main` exactly the fetched tip; use it only in a clean
clone, never where `main` holds local work. The last line prints the version you will install.

If the member names a branch (for example a release candidate not merged yet), use these lines instead of the
`git fetch` and `git switch -C main` ones (same warning about local work):

```text
git fetch origin refs/heads/<branch>:refs/remotes/origin/<branch>
git switch -C <branch> --no-track origin/<branch>
git rev-parse HEAD
git rev-parse origin/<branch>
```

The last two hashes must be equal. Tell the member which branch and version you installed. Never install from a
detached or dirty checkout without saying so. On an existing clone with local changes, do not stash or reset them:
clone into a new folder instead. If the branch is already checked out in another worktree (`git switch` refuses it),
work from that worktree after the same fetch, or use a separate clone.

**History rewritten (2026-12-10).** To remove private data before the repository became public, its history was
rewritten: commit ids and tags changed. A clone made before that date cannot follow (`git fetch --tags` refuses to
replace the old tags): make a new clone into a new folder and install from it. An installed AIWS does not depend on
the clone's URL or folder, and Agent Memory keeps its scope `git:github.com/icaceresc/aiws`.

**Repository rename (2026-12-01).** The repository was `icaceresc/aie-ws`; the old names lead to an archive, not here.
Agent Memory files memories under the remote, so move them once on that computer with
`python -B deployment/continuity/aiws-continuity/hooks/aiws_memory.py rescope --from git:github.com/icaceresc/aie-ws --to git:github.com/icaceresc/aiws --reason "repository renamed"`
(`--dry-run` first shows the count; `rescope --undo <batch>` moves them back).

### Step 1. Plan, then ask once

Run `python -B deployment/setup/aiws_setup.py plan` (add `--json` for a structured result). It changes nothing: it
reports the OS, the agents found, Orca, the existing AIWS installation and one
state per component ([Plan states](#plan-states)). `plan` exits 2 whenever something is to be installed (`MISSING`,
`UPDATE`, …): on a fresh machine that is normal, so read the table, not the exit code. Under `--root` (see
[Test profiles with `--root`](#test-profiles-with---root)) it creates the redirected home folders inside the root and
nothing outside it. With more than one Codex home (Orca's managed account homes) it prints one plan per home: the
system home first, then `## Plan for the Codex home …` for each other (`--json`: `plans`). When an earlier AIEWS
installed into OpenCode (removed in 0.9.400), `plan` ends with `## Optional cleanup: removed channel OpenCode`
(`--json`: `optional_cleanup`): the `~/.config/opencode` paths `state.json` still records and any `opencode/` folder
left in a channel. Neither `plan` nor `install` changes them; mention them to the member as an optional manual cleanup.

Summarize the plan in plain language, then ask in **one** message only what applies:

1. **Which Orca bot becomes the member's Head of Engineering** (only when Orca is installed and has bots). Setup lists
   the bots (`orca bot list`; if that fails, for example because Orca is not running, it reads the folders under
   `~/.orca/bots/` and says so). Without a choice the `orca-head-of-engineering` row is `MANUAL`. Ask on **every**
   install where Orca has bots, even with one bot: the choice changes how that bot works, and setup writes to a
   bot's `SOUL.md` only with an explicit `--orca-bot <name>` (see
   [The `orca-head-of-engineering` component](#the-orca-head-of-engineering-component)). The answer is a bot name or
   `none`. Never pick for the user and never apply it to all bots. Ask them to keep that bot idle during the install.
2. **For each `REPOINT`, in any home's plan:** may AIWS move its own marketplace from the folder the row shows to the
   stable channel `~/.aiws/channels`? `--allow-repoint` covers exactly the folders the plans show; if a source moved
   after the plan, setup blocks that move and reports it. The previous folder is left untouched.
3. **May you run live checks?** They open one fresh headless session per agent and use a little quota.

Do not ask about anything the plan already resolves. Never ask for passwords, tokens or keys.

### Step 2. Install

Always through the retention wrapper (see above):

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot <choice> [--allow-repoint]
```

The bare engine command may be used only when the member has closed every Codex session or has no Codex.
Pass `--allow-repoint` only with the user's consent. Without Orca, or when the user chose no bot, pass
`--orca-bot none` (or omit the flag). `install` prints these sections: the plan (the same report as `plan`);
`## Apply`, one line per apply (applied components, blocked ones, the backup id); `## Verify (structural)`, a table
per Codex home; `Result:`; `## Steps only you can do`; `## How to check`. It applies every detected agent in the
system homes, applies Codex in each Orca-managed Codex home (`CODEX_HOME` is set per home) and, only when another
Codex home exists, applies Codex in the system home again. It needs no `--yes`. Running it again is safe: an
installed, current component is skipped. Every apply has a backup. The report is also saved as
`~/.aiws/reports/<stamp>-install.md`. The exit code is 0 when every final state is `PASS`, `UNAVAILABLE` or `MANUAL`,
and 2 otherwise. `install --live` is refused: live checks keep their own consent through `verify --live`.

The engine must be able to write the user's agent homes. If your harness runs commands in a restricted sandbox,
request the user's approval to run `install` outside it; agent CLIs may otherwise refuse (for example, Claude Code
rejects a marketplace folder it "couldn't check"). If an apply fails, `install` stops, leaves `~/.aiws/PENDING` and
exits 1 after printing a `Recovery:` line with the exact `rollback` command (backup id and `CODEX_HOME`) and then each
`NEXT:` rollback. Report the error, run that recovery, and only then try again.

### Step 3. Hand over to the member

Give the user the report and the two lists `install` printed, in plain language:

- **Steps only you can do:**
  - Follow the `/hooks` steps for the Codex home in use. When setup cannot tell which home is in use, it flags any
    untrusted home as potentially relevant. Inactive homes are marked as not urgent. In the indicated Codex
    session, type `/hooks` and trust the `aiws-continuity` hooks. Codex asks again after every update that changes
    the plugin's files, even if the hook command is the same; until then a hook shows `Failed`. Then run `install` again.
  - Trust this folder in Codex when it asks.
  - Restart the agent sessions that were open during the install.
  - Choose the Orca bot, if not chosen yet.
  - Give consent for each `REPOINT`.
  - Any `CONFLICT`: setup left it untouched; the user decides.
  - Other `MANUAL` items with their evidence (for example an Agent Memory conflict). For a Codex home blocked by
    something other than trust, setup's own note replaces the `/hooks` line.
- **How to check:** the `verify` commands `install` prints, one per Codex home with its `CODEX_HOME` (with
  `--orca-bot <bot>` when a bot was chosen and `--root` when used); each exits 0 (structural; live checks only with
  `verify --live`). The rollbacks of this install follow, newest first (see
  [Report, undo and roll back](#report-undo-and-roll-back)).

If the user consented to live checks, run `python -B deployment/setup/aiws_setup.py verify --live --json`
(see [Verify for real](#verify-for-real)). Orca's bots and workers launch these same agents, so this installation is
all they need (see [integrations/orca/README.md](integrations/orca/README.md)).

### Antigravity (`agy`)

`install` and `verify` handle Antigravity like the other agents when `agy` is found (on PATH, or in
`%LOCALAPPDATA%\agy\bin`). Where it is not installed, every Antigravity component is `UNAVAILABLE` ("agy not found")
and Claude Code and Codex are installed as usual. Under `~/.gemini/config/` it installs the instruction file as the
global `AGENTS.md` (an existing file with custom or unknown content is a `CONFLICT`, never overwritten; a known
earlier AIWS version is updated) and the plugins `aiws` (the Skills) and `aiws-continuity` (session-start recall,
turn-end verification and Agent Memory hooks) through `agy plugin install`. In the session tested Antigravity needed
**no trust step** (its hooks ran in a fresh session right after `install`; another `agy` version may differ); restart
open `agy` sessions. `verify --live` runs one headless `agy -p ... --mode plan --sandbox` session. Orca can launch it
as a worker (`--agent antigravity --model <slug from agy models>`); if Orca answers `runtimeNotInstalled`, confirm
`agy --version` works in a new terminal and retry (the cause of one past occurrence is UNKNOWN). See
`deployment/antigravity/README.md`.

### Upgrading while agent sessions are open

A session loads its hook command lines when it starts, so it keeps running the version it started with.
Claude Code keeps the previous plugin version folder in its cache (`~/.claude/plugins/cache/aiws-local/<plugin>/<old>`),
so open Claude sessions are safe. **Codex deletes the previous version folder** in each Codex home, so an open Codex
session would run a hook script that no longer exists. With Codex sessions open (Orca workers, for example), wrap the
install with the retention tool, which puts each old folder back by an atomic rename a few milliseconds after Codex
deletes it (measured on one real upgrade: gaps of 9 ms and 4 ms, not zero) and keeps it:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot none
```

Use the member's chosen bot name instead of `none`. The tool watches the system Codex home and Orca's managed account
homes (`--codex-home DIR` to choose). It writes only into a folder that is already gone (a folder Codex left half
deleted keeps its files while the command runs and gets back only the files it lost once it ends), skips links and
junctions, offers nothing for deletion when the command fails or no newer version appeared, and prints the retained
folders: delete them when the sessions that were open end. Closing the open Codex sessions before `install` is the
alternative with no gap, and the Human's call. Then the member follows the `/hooks` steps printed by `install`.

## Plan states

| State | Meaning | What you do |
|---|---|---|
| `PASS` | Installed and equal to this release | Nothing |
| `MISSING` / `UPDATE` | Absent, or a known previous version | `install` handles it |
| `REPOINT` | An AIWS marketplace points elsewhere (for example a development checkout) | Ask the user (Step 1) |
| `CONFLICT` | User or unknown content, a plugin the user disabled, or an `orca-head-of-engineering` case below | Never change it; explain and leave it to the user |
| `UNAVAILABLE` | The agent is not installed | Report it; install it only if the user asks |
| `UNKNOWN` | A CLI failed or answered unexpectedly | Report the evidence; do not retry blindly |

If the user explicitly asks you to add a missing agent, use only that product's official installer, back up its
existing configuration folder first, then run `plan` again. Sign-in is always the user's step in their own terminal;
never run commands that print credentials.

## The `orca-head-of-engineering` component

Optional, and only with Orca. When Orca is installed and the member names a bot (`--orca-bot <name>`), setup installs
[`SOUL-block.md`](integrations/orca/companion/SOUL-block.md) into `~/.orca/bots/<name>/SOUL.md`, between these markers
(Orca has no command to edit a bot's SOUL, so setup edits the file):

```text
<!-- BEGIN AIWS Head of Engineering <version> (managed by AIWS setup; edit outside these markers) -->
<!-- END AIWS Head of Engineering -->
```

Blocks written by 0.9.300 to 0.9.501 have the same markers with `AIEWS` in place of `AIWS` (and an older role name in
place of `Head of Engineering`); setup recognizes them and replaces them in place (a mixed pair counts as an edited
marker).

- **Component ids.** Each bot setup evaluates is its own component, `orca-head-of-engineering:<bot folder>`. A plain
  `orca-head-of-engineering` row is used when there is no bot to evaluate: no Orca; `--orca-bot none` (`UNAVAILABLE`);
  Orca without bots; no choice yet (`MANUAL`); or a name that matches no bot (`CONFLICT`).
- **Selection.** Setup writes only with one explicit `--orca-bot <name>`. Without it, a bot that already has the block
  is only inspected (current: `PASS`; anything else: `MANUAL`). A name that matches more than one bot folder, or a CLI
  bot without a matching folder, is a `CONFLICT` and nothing is written. Keep the chosen bot idle during the install:
  setup rechecks `SOUL.md` right before replacing it and refuses if it changed.
- A later `install --orca-bot <name>` updates the block in place. A block pasted by hand without markers is adopted
  (wrapped in place, not duplicated).
- `rollback` removes exactly that block (or restores the hand-pasted text) and leaves the rest of `SOUL.md`.
  `verify` checks that the block matches the installed version.
- These are a `CONFLICT` and are never touched: a block edited inside the markers; a malformed marker; an unmarked
  `## AIWS Head of Engineering` section that differs from the official block; the official block pasted more than once
  without markers (also next to a marked one).
- Setup backs up `SOUL.md` first and never touches `MEMORY.md`, `AGENTS.md`, `CLAUDE.md`, `bot.json` or the rest of
  `SOUL.md`.
- Profile and adoption by hand: [companion/README.md](integrations/orca/companion/README.md).

## What install does (manual fallback)

`install` runs steps 1, 2 and 5 for you (and applies Codex in the system home once more, only when another Codex home
exists); steps 3 and 4 are the member's, after which `install` runs again. Codex keeps one home per account: the system
`~/.codex` and, with Orca, one home per managed account. Codex runs the hooks after the user trusts them with `/hooks`
in the home it uses. The order is:

1. `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py apply --yes [--allow-repoint] [--agents codex,claude,antigravity] --json` (system homes). It prints the backup id and the exact rollback command.
2. The same for Orca's Codex home, with `CODEX_HOME` set for this command only. PowerShell (setup prints it this way and
   restores the previous value even on failure):

   ```text
   $prev = $env:CODEX_HOME; try { $env:CODEX_HOME = '<Orca managed Codex account home>'; python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py apply --agents codex --yes } finally { $env:CODEX_HOME = $prev }
   ```

   On Windows, run the printed commands in PowerShell. For Bash (including Git Bash), use:

   ```text
   CODEX_HOME='<Orca managed Codex account home>' python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py apply --agents codex --yes
   ```

   Codex and Orca sessions export their own `CODEX_HOME`, so when you run setup from inside one, set `CODEX_HOME`
   explicitly for the system home (`~/.codex`) too. The report prints `Acting on CODEX_HOME` with the home it used.
3. The Human types `/hooks` in a Codex session of the home in use and trusts the `aiws-continuity` hooks. If usage
   is unknown, follow the steps for any potentially relevant untrusted home. Trust counts as effective only when
   the recorded hashes match the hooks' current content, the `aiws-continuity` files are
   in that home's plugin cache, and `codex features list` shows `hooks` and `plugins` true there.
4. Run the step 2 command again in each home (with `CODEX_HOME` set explicitly, through the wrapper).
5. `python -B deployment/setup/aiws_setup.py verify`.

`verify` reports `trust:codex` as `MANUAL` when a home in use or with unknown usage needs action.
With Orca, “in use” refers to its selected account. A plain terminal running `codex` uses the system home by default.
Without Orca (one Codex home) the same order applies with only the system home.

## Verify for real

```text
python -B deployment/setup/aiws_setup.py verify --json            # structural: installed bytes
python -B deployment/setup/aiws_setup.py verify --live --json     # fresh sessions, with consent
```

A live `PASS` means the headless command exited successfully and its stdout held the requested two-line answer: a line
quoted from the instruction file and the IDs of the installed Skills. Unrecognized output formats are `UNKNOWN`; stderr
is diagnostic, not answer evidence. The prompt asks the agent not to use tools or read files, but the check does not
inspect tool events to prove it. Report `FAIL`, `PARTIAL` or `UNKNOWN` as they are; the report records checks and
counts, not the quoted text. Do not claim loading from file presence alone.

## Verify-only requests

When the user asks only to verify, never run `install`. Run `python -B deployment/setup/aiws_setup.py verify` (add
`--orca-bot <bot>` if they have a Head of Engineering bot, so that bot is evaluated, and `--root <dir>` for a test
profile). With Orca there is one Codex home per account: run it per Codex home with that home's `CODEX_HOME` (the
commands `install` prints under "How to check"). Report the result as it is; add `verify --live` only with consent.

## Report, undo and roll back

Tell the user what is installed and verified, what is unavailable or needs their action (conflicts, the Codex
`/hooks` trust), and how to undo:

```text
python -B deployment/setup/aiws_setup.py rollback [--backup <id>]
```

To undo an install, roll back **every** apply, one `rollback --backup <id>` each, in reverse order, all of them
(all-or-nothing), then run `verify`. A backup records the `CODEX_HOME` of its apply and refuses another: roll back the
Orca-home apply with the same `CODEX_HOME`. The `~/.aiws` memory store is kept. Setup refuses an out-of-order rollback
and prints a `NEXT` line with the next backup and its `CODEX_HOME`, and refuses a backup that records a 0.9 plugin as
installed (written by an earlier release): restore that by hand as [docs/upgrade-from-0.9.md](docs/upgrade-from-0.9.md)
describes.

Known limit of the rollback: during the multi-home reverse rollback sequence, an intermediate step leaves the other
Codex home listing AIWS without its cache until the full sequence ends: run every step.

Rollback first checks everything and changes nothing if an agent or AIWS file differs from what the install left
(reported as `SKIPPED`). Otherwise it returns each agent to its recorded pre-install state through the agent's own
CLI, restores AIWS files and verifies the result. Agent settings files are never written back wholesale, so unrelated
user changes survive; pre-install copies are listed as `REFERENCE` for manual recovery. Ask the user to start new
agent sessions afterwards.

Recovery boundary: do not use the agents or edit their settings while `apply` or `rollback` runs. Pause other writers
to native instruction files during `apply`: AIWS rechecks the diagnosed file right before an update, but check and
replacement are not atomic, so a concurrent edit in that interval may be overwritten. Backup copies are checked when
created and before restoration, and rollback refuses a mismatched copy before changing the destination; these checks
are not atomic against concurrent path, symlink or backup substitution. Keep other writers stopped, preserve later
edits and inspect any rollback refusal and its named backup copy before retrying. While `plan`, `install`, `apply` or
`rollback` run, and between the plan the member approved and the `install`, nothing else may re-register the
`aiws-local` marketplace or change the chosen bot's folder, `bot.json` or `SOUL.md`. `--allow-repoint` covers the
sources `install` shows in its own preflight plan, so compare them with the approved plan. A concurrent change at the
wrong instant can still move a re-pointed source, write to a replaced bot or overwrite an edit made in that instant,
and rollback may then refuse and leave `PENDING` for manual review.
If an apply or rollback fails or is interrupted, `~/.aiws/PENDING` blocks new installs; running `rollback` again
rechecks the real state. Restoration first copies and verifies a staging item beside the destination; if copying
fails, the current destination and backup remain available for a retry. Replacing directories needs a separate rename
of the current directory, so a crash or failed reversal can leave it in the sibling `.name.restore-*/previous` path:
preserve it and the backup and compare them before manual recovery. A reported cleanup failure names its retained
path, which a later rollback reports as `REFERENCE` when the record could be saved; inspect it before any manual
cleanup. If a crash, external edit or agent CLI change leaves a state rollback cannot prove, it refuses rather than
guess and reports what to review. These operations give no general atomicity or durability guarantee against
concurrent changes, process termination or system failure.

## Installation boundaries and older identifiers

The Antigravity archive targets a selected project's `.agents/skills/` directory. Review both project and global
sources for precedence and duplicates. AIWS packages declare no runtime aliases for old Skill IDs: update old
explicit invocations and path links. Plugin cache upgrade and runtime discovery depend on the relevant CLI.

Renamed Skill IDs: `ai-work-system-orchestrator` → `aiws-orchestration`, `model-development` → `data-science`,
`semantic-data-dictionary` → `data-dictionary`; the earlier candidates `development`, `infrastructure` and
`cybersecurity` became `aiws-development`, `aiws-infrastructure` and `aiws-cybersecurity`. The domain Skills
(`aiws-development`, `aiws-infrastructure`, `aiws-cybersecurity`, `data-*`, `presentation-design`) are no longer part
of AIWS: they live in the optional package [aiws-skills](https://github.com/icaceresc/aiws-skills), which you copy
into your agent's skills directory if you want them. A reinstall of AIWS removes them from the `aiws` plugin.

**The rename from AIEWS to AIWS.** Releases 0.9.300 to 0.9.501 spelled the system AIEWS: Skills `aiews-*`, plugins
`aiews` and `aiews-continuity` in the `aiews-local` marketplace, scripts `aiews_*.py`, variables `AIEWS_*` and the data
home `~/.aiews`. Everything now uses AIWS (`aiws-*`, `aiws`, `aiws-continuity`, `aiws-local`, `aiws_*.py`, `AIWS_*`,
`~/.aiws`). Setup does not migrate, retire or coexist with an earlier install: if `~/.aiews` (or `AIEWS_HOME`) exists,
or `~/.aiws` holds a 0.9.2 install (its `state.json` records a version older than 0.9.300), `plan`, `detect`, `verify`,
`apply` and `install` stop before any write and point to [docs/upgrade-from-0.9.md](docs/upgrade-from-0.9.md), the steps
to move from 0.9 to 0.10 by hand. Have the user follow the `/hooks` steps printed by `install`, as after any update.
The data home is `AIWS_HOME` or `~/.aiws`; a home with setup's `state.json` is accepted, and one without it
only when every top-level entry is one setup or the hooks write (`backups`, `reports`, `releases`, `channels`,
`memory`, `events`, `guard`, `live-loop`…): otherwise `install` and `apply` stop before any write, and `verify` prints
its results but saves no report there. Rollback is `aiws_setup.py rollback --backup <id>` per apply, in reverse order.

The Windows bootstrap and the Python setup are distinct installation paths. The bootstrap normalizes lone CR and
trailing newlines as well as CRLF and leading BOMs when comparing the instruction file; Python normalizes CRLF and
one leading BOM only, so the same file may have different states. The bootstrap recognizes its allowlisted 0.8.3 and
0.9.203 fingerprints for an explicit `-UpdateCore`; Python uses `worker/core_fingerprints.json` and unchanged
setup-owned files. Both preserve unknown content. For Codex, the bootstrap registers the checkout's `dist/codex`
marketplace; Python setup uses the channel under `~/.aiws/channels/codex`. When `aiws-local` already points to the
other location, inspect ownership: Python reports `REPOINT` and needs consent, while the bootstrap refuses a different
marketplace root for manual reconciliation.

## Project continuity (0.9.201)

Setup also installs `aiws-continuity`, a separate hook plugin from the same `aiws-local` channels (`continuity:*`
components). At session start it gives the agent the repository's active `project/plans/` mission; at turn end it
warns once about inconsistent project control. Its hooks only read; they never write, close or approve a plan. Codex
runs them only after the user trusts them with `/hooks` in the home it uses, again after every release that changes the
plugin bundle.

- Initialize a repository (idempotent, never overwrites): `python -B deployment/setup/aiws_setup.py init --repo <path>`.
  Check one: `python -B deployment/setup/aiws_setup.py check --repo <path>`.
- Disable without uninstalling: `AIWS_CONTINUITY=off` in the agent's environment, or the agent's own plugin disable
  (`claude plugin disable aiws-continuity@aiws-local`, `agy plugin disable aiws-continuity`; Codex: leave its hooks
  untrusted in `/hooks`). Setup reports a disabled plugin as `CONFLICT` and never re-enables it.
- Remove everything an apply installed: `rollback --backup <recorded-id>`.

Runtime details and limits: `deployment/continuity/README.md`.

## Agent Memory (0.9.202, experimental)

The same plugin carries Agent Memory: one local SQLite store per workstation (`~/.aiws/memory/memory.db`) shared by
Claude Code, Codex and Antigravity. At session start the agent receives this project's most recent memories as data;
at turn end, once per session and only after the repository changed, it is reminded to save reusable learnings.
Agents may merge duplicates and forget obsolete memories themselves (logged, snapshotted, `restore` undoes it); only
the Human can `purge`. It also completes `project/context.md` or `project/plans/` in a repository that already has one.

- Status, review and the CLI: `python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiws_memory.py status|review|search ...`
  (or ask the agent: "review the memory").
- Codex: trust the hooks with `/hooks` in the Codex home in use after install and after every release that changes
  the plugin bundle. Orca can use a managed account home or the system home. Follow the steps setup prints.
- Repository rename: `aiws_memory.py rescope --from git:github.com/<owner>/<old> --to git:github.com/<owner>/<new> --reason <why> --origin <agent> [--dry-run]`
  moves a scope; `--dry-run` is read-only and needs an existing store. `rescope --undo <batch> --reason <why>` moves
  back only the memories of the latest batch: undo later batches first.
- Pause: `aiws_memory.py disable` (persistent; `enable` undoes it) or `AIWS_MEMORY=off`. Memories are kept.
- Move to another computer: `export --out <file>` there, copy the file and its `.json` manifest, then `import <file>`
  (or `import <file> --merge`, which adds the missing memories by UID; a plain import replaces the store). Never sync
  the live `memory.db` through Git, OneDrive or a share.
- From 0.9: [docs/upgrade-from-0.9.md](docs/upgrade-from-0.9.md) exports the old store and imports it here.

## Never

- Overwrite, merge or delete user content, other plugins, Skills or settings.
- Install agent products or Orca unless the user asked; log in for the user; change the agent's permission modes.
- Choose the Orca bot for the user, or edit any bot file other than the marked block in its `SOUL.md`.
- Read credential stores, or print instruction files' contents into chat.
- Delete an old `~/.aiews-0.9` or `~/.aiws-0.9.2` folder (see [docs/upgrade-from-0.9.md](docs/upgrade-from-0.9.md)): removing it
  is the user's decision.

## Test profiles with `--root`

`--root <dir>` redirects the setup engine's own home paths and sets HOME, USERPROFILE, AIWS_HOME,
CODEX_HOME and CLAUDE_CONFIG_DIR for child processes; setup's own files, backups
and reports then live under the root. It is **not a sandbox**: other variables, including APPDATA, LOCALAPPDATA and XDG
paths, remain inherited; executable discovery uses the real environment, and native CLIs may access other locations,
caches or credentials. The JSON field `isolated_root` names the redirected root for compatibility; it does not mean the
native CLI is isolated.

- **When the member asks for an install under `--root`** (a test profile they set up), do it: run `install --root <dir>`
  (and `plan --root <dir>` first) with the other flags the same way. Tell them what `--root` redirects and what it does
  not; whether that is isolation enough is their decision. Never run `--live` checks under `--root`.
- **Without such a request, never use `--root` for a real install.**
- For agent-free checks, use the mocked temporary fixtures in `deployment/setup/test_aiws_setup.py`; a trial of real
  CLIs needs an independently isolated environment.
