# JP-AIEWS-09203 — Polish 0.9.202 (patch release v0.9.203)

Objective: publish v0.9.203 with the same 0.9.202 capabilities, polished: a deterministic Evidence Loop suite on Windows, a true `project/context.md`, no demo memories in `scratch/` scopes, a decision brief on the three synthetic Codex trust entries, and the release. Nothing functional is removed or redesigned.

Source: Job Packet from the Strategic Companion (Human GO 2026-11-20). Branch `icaceresc/aiews-09203` from `main` at `c1fc91f`.

status: active
commits: authorized

Authorizations: branches, commits, push of the change branch, PR to `main`, local installation for verification with the official setup (keeping its backups and rollback), reversible `forget --reason` of memories in `scratch/` demo project scopes. Gate: after the PR is green and steps 1–4 are done, report to the Strategic Companion and wait for its explicit OK relaying the Human's GO before fast-forwarding `main`, tagging `v0.9.203`, publishing the GitHub Release (same asset layout as v0.9.202), installing from the tag and deleting the temporary branch. Not authorized: removing the Codex trust entries, `purge`, touching memories in real project scopes, the AIWS → AIEWS rename or Orca integration (0.9.300), a ChatGPT ZIP upload, changing repository visibility, force-push or history rewriting.

- [ ] Flaky Evidence Loop test on Windows: root cause found and fixed; 10 consecutive clean local Windows runs; CI on Linux and Windows
- [x] `project/context.md` true and concise for 0.9.203: the stale "candidate not published" section is now the published Agent Memory summary; the header states the 0.9.203 work; continuity `check` PASS
- [x] Demo memories in `scratch/` scopes forgotten with reason (reversible); real scopes untouched: the only scratch scope (`.../scratch/tmp-jp13-21010/demo/alpha`) had 3 active memories, forgotten with `forget --reason --origin claude-code` (restore logged); active 17 -> 14, all 14 in real project scopes and unchanged; no purge
- [x] Codex trust entries: location, removal effect and recommendation reported (not removed): they are `[projects.'...']` sections in the system `~/.codex/config.toml` of the workstation profile that ran JP-AIWS-09201 (paths recorded in `evals/aiws-09201/REPORT.md`); this workstation's system and Orca-account Codex homes contain none of them; recommendation in the gate report
- [ ] Release prep: version bump, release note `distribution/RELEASE-0.9.203.md`, PR to `main`, CI green on Linux and Windows
- [ ] Gate: report to the Strategic Companion and receive the explicit OK
- [ ] Publication: fast-forward `main`, annotated tag `v0.9.203`, GitHub Release with the v0.9.202 asset layout, downloaded assets verified, install from the tag, temporary branch deleted
- [ ] Closure: plan completed, context `active_plan: none`
