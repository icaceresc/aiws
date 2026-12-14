# Changelog

One entry per release. A release keeps its full note, `distribution/RELEASE-<version>.md`, only while the repository
links to it; older notes stay in Git history. The release-closure check reads the note of the version named in
`distribution/plugin.json`.

## 0.10.1: first beta findings
Three findings from the first day of real use of 0.10.0 (tagged `v0.10.0`, no separate release). Note: [RELEASE-0.10.1](distribution/RELEASE-0.10.1.md).

- **Head of Engineering fast lane.** The role text, the SOUL block, the Orca guides and the Smart Routing table now say the same
  rule: by default one agent does the task directly from a 3 to 5 line prompt (what to do, how to check it is done); a
  coordinating agent only for hours of work or parallel parts, and it decides how many Workers; cross-family review only
  for risk (public code, security, data, anything irreversible); guard, checks, CI and the Human's decisions always stay.
  The old role name "Companion" is replaced in live text; `check_routing.py` holds the rule.
- **`verify` and Codex.** With several Codex homes, `trust:codex` now tells the home in use (the account Orca selects) from
  inactive ones, prints no account identity, and says when it cannot know (an unanswered Orca query counts as unknown, never
  as inactive). An inactive home still appears, marked not urgent, and no longer sends the Human to `/hooks`.
- **Antigravity quota.** `agy -p /usage` from Git Bash became `C:/Program Files/Git/usage` and spent a model call;
  `smart-routing.md` now says to use PowerShell or `MSYS_NO_PATHCONV=1`, and prefers `orca account list --json`.

The plugin `aiws-continuity` changes version, so Codex asks for `/hooks` trust again in the home it uses. Released as
[v0.10.1](https://github.com/icaceresc/aiws/releases/tag/v0.10.1).

## 0.10.0: half the size, one name, standard words
A smaller AIWS: 558 tracked files and 99,164 lines before phase 0 (`f0f9200`), 216 files and 43,968 lines at the end of phase 5
(`0c22ede`; `git diff --shortstat f0f9200 0c22ede`: 528 files changed, 3,905 insertions, 39,685 deletions). The release note is
[RELEASE-0.10.0](distribution/RELEASE-0.10.0.md); the by-hand steps from 0.9 are in [docs/upgrade-from-0.9.md](docs/upgrade-from-0.9.md).

**Breaking: clean install.** Every identifier now says AIWS (`aiws-*` Skills, `aiws` and `aiws-continuity` plugins in
the `aiws-local` marketplace, `aiws_*.py`, `AIWS_*`, `~/.aiws`). Setup does not migrate, retire or coexist with an AIEWS
install (`~/.aiews`, 0.9.300 to 0.9.501) or an AIWS 0.9.2 one (`~/.aiws`): it stops with a pointer to the runbook (#10).

| Phase | Change (PR) | Before (`f0f9200`) → after (`0c22ede`) |
|---|---|---|
| 0 | Unused PNG and SVG and five release notes removed, replaced by this file (#6) | |
| R1, 1 | Archived campaigns and plans leave the tree for the tag `archive/pre-half-cut`, after the rename of their text (#7, #8) | `evals/` 345 → 80 files; `project/plans/` 52 → 10 |
| 2 | The eight domain Skills, their evals and validators move to [aiws-skills](https://github.com/icaceresc/aiws-skills); Orca material moves to `integrations/orca/` (#9) | `skills/` 10 → 2 Skills (`aiws-orchestration`, `skill-engineering`), 33 → 9 files |
| R2 | Rename of every internal name; clean install (#10) | `aiws_setup.py` 2,873 → 2,607 lines; `test_aiws_setup.py` 3,136 → 2,901; `aiws_memory.py` 1,792 → 1,291; `test_aiws_memory.py` 1,177 → 772; `bootstrap.ps1` 410 → 411; `INSTALL.md` 504 → 433 |
| 3 | Standard words instead of own vocabulary (AGENTS.md, task prompt with a done criterion, agent permission modes, coordinating agent), a fast lane, a rule-to-control table (`worker/rule-controls.md`), READMEs only in English and Spanish (#11) | `worker/aiws-worker.md` 104 lines, 13,155 bytes → 52 lines, 6,883 bytes; `README.md` 233 → 65 lines; READMEs 6 → 2 |
| 5 | CodeQL, weekly Dependabot for Actions, pinned `gitleaks` scan (#12); live proof of the hooks in Antigravity and their limits, `docs/antigravity-hooks.md` (#14); review findings as tests that failed first, with two installer fixes and the rule in `AGENTS.md` (#15); strict auto-merge policy and the `merge-class` gate, `docs/auto-merge-policy.md` (#13) | |

Fixes found while doing this: setup could stop on Windows at the folder rename (`PermissionError`, WinError 5), now
retried by `tools/fs_retry.py`; the wrapper `tools/retain_previous_plugins.py` read the wrong command when an option value
looked like a verb and wrote its scratch before the clean-home guard; the live check asked for a row the shorter
instruction file no longer has (it now quotes a sentence of it).

Tagged `v0.10.0`, with no separate GitHub release.

## 0.9.501: AI Work System again
Back to the name AIWS, keeping the technical identifiers; current Smart Routing table. Note: [RELEASE-0.9.501](distribution/RELEASE-0.9.501.md).

## 0.9.500: controls you can see working
Hook trust by content hash, guard liveness canary, report check, regression set, release-closure check and a local
event record. Note: [RELEASE-0.9.500](distribution/RELEASE-0.9.500.md).

## 0.9.400: from strong guides to working sensors
Command guard and exposure sensor, token meter (`tools/token_meter.py`), live Evidence Loop, verified reports and
shorter session-start text. The 0.9.400 release note is no longer kept in the tree; see Git history.

## 0.9.303: Antigravity as a verified third channel
Antigravity documented and verified as a channel of the same install; Orca can run Antigravity workers.

## 0.9.302: lean, quiet and installable
Fewer tokens per session, no slow-hook warnings, a leaner Smart Routing. Note: [RELEASE-0.9.302](distribution/RELEASE-0.9.302.md).

## 0.9.301: tell your agent to install it
One `install` command; the root `AGENTS.md` sends install, update, repair and verify requests to `INSTALL.md`; the
Orca companion component.

## 0.9.300: the first product, at home in Orca
Renamed to AIEWS; keeps the 0.9.203 capabilities and adds the Orca Strategic Companion profile. Note: [RELEASE-0.9.300](distribution/RELEASE-0.9.300.md).

## 0.9.203: Software Garden (polish)
Patch of 0.9.202; nothing functional removed. Note: [RELEASE-0.9.203](distribution/RELEASE-0.9.203.md).

## 0.9.202: Software Garden
Project persistence, the Evidence Loop verifier restored and an experimental Agent Memory shared by the agents of
one workstation. Note: [RELEASE-0.9.202](distribution/RELEASE-0.9.202.md).

## 0.9.201: Project Persistence
Project and scratch persistence made automatic where agents offer native hooks. The 0.9.201 note is no longer kept in the tree.

## 0.9.2: Renaissance
Two foundations (Orchestration and Worker Core), ten Skills, four essential capabilities. The 0.9.2 note is no longer kept in the tree.
