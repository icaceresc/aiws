# Changelog

One entry per release. A release keeps its full note, `distribution/RELEASE-<version>.md`, only while the repository
links to it; older notes stay in Git history. The release-closure check reads the note of the version named in
`distribution/plugin.json`.

## Unreleased: one name, AIWS
Every identifier now says AIWS (`aiws-*` Skills, `aiws` and `aiws-continuity` plugins in the `aiws-local` marketplace,
`aiws_*.py`, `AIWS_*`, `~/.aiws`). Setup is a clean install: it does not migrate, retire or coexist with an AIEWS install
(`~/.aiews`) or an AIWS 0.9.2 one (`~/.aiws`), and stops with a pointer to [docs/upgrade-from-0.9.md](docs/upgrade-from-0.9.md),
the by-hand steps from 0.9 to 0.10. The eight domain Skills live in [aiws-skills](https://github.com/icaceresc/aiws-skills);
Orca material is under `integrations/orca/`; the Orca role is called Head of Engineering.
Security CI workflows and Dependabot config: CodeQL for Python and GitHub Actions (`.github/workflows/codeql.yml`),
weekly Dependabot updates for GitHub Actions (`.github/dependabot.yml`), and pinned MIT-licensed `gitleaks` secret
scanning (`.github/workflows/secret-scan.yml`, `.github/gitleaks.toml`).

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
