# JP aiws-rename — the repository is called aiws; READMEs redesigned for phone

status: completed
commits: authorized

Job Packet by Punky (Strategic Companion), approved by the Human on 2026-12-01 (item "AIWS: renombrar el repo a aiws y READMEs nuevos con Rohan"). Project Orchestrator: the Orca worker on branch `icaceresc/aiws-rename` (Claude Code, `claude-sonnet-5-5`). This plan's writer is that Orchestrator, or whichever worker Punky sends to continue it.

## Objective

The project is called AIWS and nothing else: the GitHub repository and the local copy are named `aiws`, and the six README languages have a new design by Rohan (the crew's art-director bot) that renders well in the GitHub mobile app. Old links keep working.

## Authorizations that still apply

Commits, push of a change branch, PR, all checks; merging the closure PR that touches only this plan and `project/context.md` once it is green (Punky, Gate 3). Steps d and e below were approved by Punky (Gate 3, decision D1 = A: a new Orca repo id, the old registration `40be75a7-0405-4e39-aa8b-a5968c56d6a5` left as it is). Not authorized: release, tag, new version number, force-push, history rewrite, touching other repositories, deleting any workspace not created by this mission. Internal identifiers (`~/.aiews`, `aiews_*.py`, `AIEWS_*`, plugin ids, hook names) stay out of scope. The leftover workspaces `aiws-routing-hotfix`, `review-a-09501`, `review-b-09501` and `aiews-multihumano-research` are neither used nor deleted; only `git worktree repair` touches their `.git` file.

## Steps

- [x] Sources read: the installer stages plugins into `~/.aiews/channels` and records neither the clone URL nor its folder; plugin manifests carry no repository URL; the AIEWS Monitor (`C:/Dev/AIE/aiews-monitor`) does not point at this repository; Agent Memory scopes by remote (`git:<origin>`); Orca's CLI cannot change a registered repo's path (`repo add` makes a new id)
- [x] Gate 1 (Punky): files, rename steps with rollback and Rohan's phone mock approved; picture fallback must be the dark variant; system fonts only
- [x] Gate 2 a: `gh repo rename aiws` (2026-12-01); `icaceresc/aie-ws` and `icaceresc/ai-work-system` redirect: `gh repo view`, `gh api` and `git ls-remote` on all three names return the same `main` and tag `v0.9.501`; the v0.9.501 release resolves under `/aiws`
- [x] Gate 2 b: `origin` set to `https://github.com/icaceresc/aiws.git` (config shared by the main checkout and its worktrees)
- [x] Gate 2 c: Agent Memory `rescope` of 47 memories `git:github.com/icaceresc/aie-ws` → `git:github.com/icaceresc/aiws`, batch `5f24157c`, automatic snapshot taken (undo: `rescope --undo 5f24157c`)
- [x] READMEs (six languages), INSTALL.md, AGENTS.md, `tools/measure_overhead.py` and Rohan's visuals (hero, hierarchy, controls in light and dark; framed flags): PR #56, squash `f7aca16` on `main`; PR checks `aiews-checks`, `evidence-loop-windows`, `windows-bootstrap` SUCCESS (run 46652312723); the same suite run locally: 30 commands exit 0, clean tree; `main` push CI run 46653511616 SUCCESS
- [x] Phone render: each README rendered by GitHub's own Markdown API with github-markdown-css 5.8.1 in Orca's browser at 390×844 (mobile), light and dark, plus an English desktop render; no horizontal scroll (scrollWidth 390) in any language, no broken local image, no broken relative link; light loads the `-light` images, dark the `-dark` ones; Punky reviewed the screenshots (Gate 3). The mermaid block renders on github.com, not in this local render; the GitHub mobile app itself was not checked
- [x] Install check without touching the live install: a clean clone from `https://github.com/icaceresc/aiws.git` (0.9.501): `plan` has no action, `verify` 17/17 PASS (exit 0), `trust:codex` PASS in both Codex homes; a clone through the old URL `icaceresc/aie-ws` clones, fetches and `verify` 17/17 PASS
- [x] Gate 3 (Punky): PR #56 merged; local `main` fast-forwarded to `f7aca16` and clean
- [x] d. Move the local folder `C:/Dev/AIE/aie-ws` to `C:/Dev/AIE/aiws`: done by Punky on 2026-12-07 with Orca restarted. Evidence (checked 2026-12-07 by the closing worker): `C:/Dev/AIE/aiws` exists; `git worktree list` lists `C:/Dev/AIE/aiws` on `main` at `01c32f6` and the live worker worktree `C:/Users/<user>/orca/workspaces/aiws/cachalot` on `icaceresc/close-jp-aiws-rename` at `01c32f6`, with no prunable entry; the five old workspaces under `C:/Users/<user>/orca/workspaces/aie-ws/` (`aiws-rename`, `aiews-multihumano-research`, `aiws-routing-hotfix`, `review-a-09501`, `review-b-09501`) no longer exist and are no longer registered in git.
- [x] e. Orca registers the new folder: `orca repo show --repo path:C:/Dev/AIE/aiws --json` returns repo id `4db9aefa-e1b9-46a7-bebb-6805fa384c31` (path `C:/Dev/AIE/aiws`, display name `aiws`, remote `origin` `icaceresc/aiws`). The old registration `40be75a7-0405-4e39-aa8b-a5968c56d6a5` was left as it is.
- [x] Verify d and e: `git -C C:/Dev/AIE/aiws status --short --branch` gives `## main...origin/main` with no changes; `git -C C:/Dev/AIE/aiws remote -v` shows `https://github.com/icaceresc/aiws.git` for fetch and push; `git worktree list` resolves from the worktree; `orca repo show` shows the new id `4db9aefa-e1b9-46a7-bebb-6805fa384c31`; `git fetch origin main` leaves `main` and `origin/main` both at `01c32f6499e3a8c0af6107f2538a3e56848b5c33`.
- [x] Close: this plan is `completed` with the evidence of d and e; `project/context.md` has `active_plan: none` and its "in progress" paragraph is now "done". The closure PR touches only these two files. Report to Punky: new Orca repo id `4db9aefa-e1b9-46a7-bebb-6805fa384c31`; the four leftover workspaces named in this plan (`aiws-routing-hotfix`, `review-a-09501`, `review-b-09501`, `aiews-multihumano-research`) were not touched; the old folder `aiws-rename` was also already gone and is not in git's worktree list.
