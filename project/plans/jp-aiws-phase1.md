# jp-aiws-phase1 — Phase 1 checks and the approved cuts

Objective: move more AIWS rules from instructions into checks that fail by themselves, and remove process that produces no product. Human-approved scope: Phase 1 steps 1.1 to 1.5, the archive and context cuts, the prose dedupe with the check-before-prose rule, and the freeze of `aiews_events.py`. Out of scope: Phase 2 steps 2.1, 2.2, 2.3, 2.5 and Phase 3. Direction: AIWS stays a small, agnostic, general-purpose tool for anyone improving agentic work.

status: completed
commits: authorized

Each pull request had an independent review by a family other than its author's. The Human merges; the order that avoids rework is #2, then #1 (stacked on #2), then #3, then #4.

- [x] 1.1 `tools/check_all.py`, the single list CI calls, with `--list`, `--only`, `--fail-fast`: PR #2 (Codex; reviewed by Antigravity, two small fixes applied; 3 CI jobs green)
- [x] 1.2 `tools/check_plans.py` validates the active pointer and only the plans a PR changes, with failing fixtures for six cases: PR #2
- [x] 1.3 `evals/aiws-09501/check_routing.py` runs in `check_all`/CI, with a failing fixture: PR #2
- [x] 1.4 `tools/check_links.py` (relative links, changed files by default, `--all`), known broken links fixed, registered in `check_all`: PR #1 (Antigravity; reviewed by Codex, four findings fixed; one documented limitation: a reference definition whose destination is on the next line is not read)
- [x] 1.5 Local "what shipped" sample (aggregates only, no new tool), shown to the Companion in the report: seven days, 3 commits on `main` (history was rewritten for publication), 6 Claude sessions in this folder, 5.9 M input-equivalent tokens, 0.24 M output; Codex none read, Antigravity UNKNOWN
- [x] Cuts: 42 completed plans to `archive/pre-half-cut:project/plans/archive/`, 9 closed evals campaigns (230 files) to `archive/pre-half-cut:evals/archive/`, both with an index; `project/context.md` from 15 KB to 7.7 KB; broken relative links 21 before and 21 after: PR #3 (Claude; reviewed by Codex, four findings fixed)
- [x] One owner per rule (DONE checks live in Worker Core section 7), `orca-loop.md` step 2 vs `SKILL.md` resolved, the check-before-prose rule added (idea from brainmaxxing, MIT, no text copied), `aiews_events.py` frozen with a note: PR #4 (Claude; reviewed by Antigravity, one suggestion applied)

Verification: each PR's CI (`aiews-checks`, `evidence-loop-windows`, `windows-bootstrap`) green at its last push; the local run of the CI list passes except the builders (they refuse to overwrite an existing local `dist/`) and `deployment/setup/test_aiews_setup.py` (known `Access is denied` baseline on the personal workstation, identical on `main`). `tools/check_private_terms.py --history --require` finds 0 private terms at HEAD and 0 in the commits reachable from the branches; it still fails locally because it also scans stale local branches of the pre-publication history.

Pending outside this mission's DONE: the Human's review and merge of the four pull requests; Phase 2 and Phase 3 decisions.
