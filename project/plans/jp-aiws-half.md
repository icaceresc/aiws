# jp-aiws-half — cut AIWS to half, rename everywhere, replace own vocabulary with standards

Objective: make AIWS small, understandable and agnostic. Human-approved scope (Isa, 2026-12-11): phases 0, R1, 1, 2, R2 and 3 of the analysis "AIWS a la mitad". Out of scope: phase 4 (code redesign) and phase 5 (additions). One small pull request per phase, CI green; the Human merges, never the Worker. Independent review by another family only for risky changes (installer, migration, guard).

status: active
commits: authorized

Approved decisions: domain skills move to an optional package; READMEs only in English and Spanish; Orca becomes a separate integration; archives go to a tag pinned by SHA (the Worker may create and push that tag); the AIEWS to AIWS rename is complete, including internal names (`aiews_*.py`, `AIEWS_HOME`, `~/.aiews`), with a reversible migration of this workstation's install and a backup first. Phase 3 also replaces own vocabulary with standards (AGENTS.md for the Worker Core, the Agent Skills format, a short prompt with a done criterion instead of the Job Packet, agent permission modes instead of A0-A3, issues and PRs where they suffice) and adds the fast lane.

Stop and ask the coordinator when something breaks the install or when something outside this plan would have to be deleted.

- [x] 0 Hygiene: unused PNG and SVG removed and five unreferenced release notes replaced by `CHANGELOG.md` (the release-closure check needs the current note and INSTALL links six older ones, so those stay): `check_all` checks and link check pass (PR #6)
- [x] R1 Rename AIEWS to AIWS in the archived text (`evals/archive`, `project/plans/archive`): 19 files, 143 lines, 19 paths renamed with `git mv`; four plans that narrate the renames themselves keep the old wording; both archive indexes say so; the phase 2 material is renamed where it lands (R2): `check_links --all` 0 broken, continuity, trace, routing, links, plans and private-term tests pass, JSON still parses (PR #7)
- [x] 1 Archive `evals/archive` and `project/plans/archive` (274 files, 28.5k lines) to the annotated tag `archive/pre-half-cut` on `522d9fc` (pushed), with the indexes kept inside the tag; live references now point to the tag; `check_links` no longer lists the two archived policy files (PR #8)
- [ ] 2 The eight domain Skills, their evals and validators move to the public repository `icaceresc/aiws-skills` (own README, licence, CI, same two rulesets); the Orca material moves to `integrations/orca/` beside a future another ADE folder under `integrations/`; builders, installer, parity checks, `check_all` and the orchestration validator stop expecting the domain Skills; the Orca text and the READMEs say Head of Engineering and carry no bot or user names (installer-bound markers keep their text until R2)
- [ ] R2 Rename the rest, internal names included, with a reversible migration of this install and a backup first
- [ ] 3 Standards instead of own vocabulary, the fast lane, a shorter Worker instruction file with a rule-to-control matrix
- [ ] 5 Revised phase 5, after phase 3: (1) every agent error becomes a failing test or check first and is fixed after, written as one line in AGENTS.md with a real example in the repository; (2) low-risk auto-merge in aiws and aiws-skills only with green required CI and an approval from an agent of another family, on safe paths (docs, tests, non-sensitive code), while the installer, guard, hooks, `.github/` and anything touching secrets or permissions still need the Human, and no agent merges a change to its own CI; (3) secret scanning with push protection, Dependabot and static analysis (CodeQL or a free equivalent). Ruleset and repository setting changes are authorized, but the exact change goes to the coordinator before it is applied. No measurement of what was delivered.

Evidence goes here as each step closes.
