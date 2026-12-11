# Upgrade from 0.9 to 0.10

AIWS 0.10 is installed on a clean machine only. `aiws_setup.py` does not migrate, retire or coexist with an earlier
install: when it finds one `plan`, `detect`, `verify`, `apply` and `install` stop before writing anything and point here (`rollback` of an existing backup, `init` and `check` still run).

It stops for either of these (`require_clean_homes` in `deployment/setup/aiws_setup.py`):

- an AIEWS home: `~/.aiews`, or the folder in `AIEWS_HOME` (releases 0.9.300 to 0.9.501 spelled the system AIEWS);
- an AIWS home of 0.9.2: `~/.aiws`, or the folder in `AIWS_HOME`, whose `state.json` records a version older than 0.9.300.

You do this by hand, once. Nothing here is deleted: the old folders are renamed and stay as your backup.

## Before you start

- Close the agent sessions that use AIWS (Claude Code, Codex, Antigravity) so nothing writes to the old homes.
- Have the 0.10 repository cloned, as [INSTALL.md](../INSTALL.md) describes.
- Write down the folders to move. On Windows `~` is `%USERPROFILE%`. The commands use the default homes `~/.aiews` and
  `~/.aiws`; if `AIEWS_HOME` or `AIWS_HOME` is set, use the folder it names instead, in every step (also in 1 and 2).

## 1. Back up the old homes

Copy each old home to a backup folder outside the old home, for example `~/aiws-backup-0.9`:

```text
mkdir -p ~/aiws-backup-0.9
cp -a ~/.aiews ~/aiws-backup-0.9/aiews       # if it exists
cp -a ~/.aiws  ~/aiws-backup-0.9/aiws-0.9.2  # only if its state.json records a version older than 0.9.300
```

(PowerShell: `New-Item -ItemType Directory` and `Copy-Item -Recurse`.) If the old home has a `SHA256SUMS`, check it against the copy.

## 2. Export Agent Memory

Agent Memory lives in `<home>/memory/memory.db`. Export it with the script of the install that wrote it. The export
writes the file and a manifest next to it, `<file>.json`:

```text
python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_memory.py export --out ~/aiws-backup-0.9/aiews-memory.db
python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py export --out ~/aiws-backup-0.9/aiws-0.9.2-memory.db
```

The first line is for AIEWS (0.9.300 to 0.9.501), the second for AIWS 0.9.2 (its script keeps the name
`aiews_memory.py`). Run only the one that applies. `verify-backup <file>` checks a file against its manifest.

## 3. Remove the old plugins with each agent's CLI

Claude Code (names as setup 0.9 installed them; `claude plugin list` shows what is really there):

```text
claude plugin uninstall aiews-continuity@aiews-local --scope user
claude plugin uninstall aiews@aiews-local --scope user
claude plugin marketplace remove aiews-local
```

Codex, once for each Codex home (set `CODEX_HOME` to that home; with Orca there is the system home and one per account):

```text
codex plugin remove aiews-continuity@aiews-local
codex plugin remove aiews@aiews-local
codex plugin marketplace remove aiews-local
```

Antigravity: `agy plugin uninstall aiews-continuity` and `agy plugin uninstall aiews`.

A 0.9.2 install used other plugin names: take them from `claude plugin list` and `codex plugin list`, and remove them
the same way. An Orca bot's `SOUL.md` needs no manual change: `install` recognises the earlier Companion blocks and
replaces them between its markers.

## 4. Rename the old homes

```text
mv ~/.aiews ~/.aiews-0.9
mv ~/.aiws  ~/.aiws-0.9.2     # only for a 0.9.2 install
```

(PowerShell: `Rename-Item`.) Setup never reads or writes `*-0.9*` folders. Delete them only when you decide to.

If `AIEWS_HOME` or `AIWS_HOME` is set, those variables name the homes: move the folders they point to, and unset or
repoint the variables so they no longer name an old home (`AIEWS_HOME` must name nothing that exists).

## 5. Install 0.10

From the clone:

```text
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install
```

`plan` changes nothing and must no longer stop with the message that sent you here.

## 6. Import the memories

```text
python -B deployment/continuity/aiws-continuity/hooks/aiws_memory.py import ~/aiws-backup-0.9/aiews-memory.db --merge
```

Run it from the clone: the script there writes to the new store (`AIWS_HOME`, default `~/.aiws`).

`import` reads both the AIWS and the AIEWS backup format and refuses a file whose SHA-256 does not match its manifest.
`--merge` adds missing memories; run it once per exported file. Then trust the new hooks with `/hooks` in each Codex home.

## Going back

Until step 3 nothing has changed. Afterwards, return to the old install by the step you reached:

- **After step 3, before step 5** (no 0.10 yet): rename the old folders back as step 4 renamed them (if you did that
  step), then re-add what setup 0.9 added.
- **After step 5** (0.10 installed): remove it first with `aiws_setup.py rollback` per home, in reverse order, then
  move the new `~/.aiws` aside (for example to `~/.aiws-0.10`; its memory store is kept there), rename `~/.aiews-0.9`
  back to `~/.aiews` (and `~/.aiws-0.9.2` back to `~/.aiws`), then re-add what setup 0.9 added.

What setup 0.9 added:

```text
claude plugin marketplace add ~/.aiews/channels/claude --scope user
claude plugin install aiews@aiews-local --scope user
claude plugin install aiews-continuity@aiews-local --scope user
codex plugin marketplace add ~/.aiews/channels/codex
codex plugin add aiews@aiews-local
codex plugin add aiews-continuity@aiews-local
```

The memories you exported stay in the backup folder.
