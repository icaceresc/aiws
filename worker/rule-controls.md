# Rules and the controls that enforce them

`worker/aiws-worker.md` is the text every session loads. This table says, for each rule, what enforces it today. "Advice only" means no code stops the agent from breaking it: the model, the permission mode of the agent or a human reviewer is the only barrier. Checked by reading `deployment/continuity/aiws-continuity/hooks/aiws_guard.py`, `aiws_continuity.py`, `tools/check_plans.py` and `tools/check_all.py` on the commit that adds this file.

| Rule (section of the instruction file) | Enforced by | Where |
|---|---|---|
| Never print or list environment variables in bulk; never print a sensitive variable (5) | Guard, rule `environment-exposure` | `aiws_guard.py`, `test_aiws_guard.py` |
| Never disable or weaken a sandbox or permission check (5) | Guard, rule `sandbox-disable` | same |
| Never bypass or redirect Git hooks, e.g. `--no-verify` (5) | Guard, rule `hook-bypass` | same |
| Never select processes by name or pattern (5) | Guard, rule `process-by-name` | same |
| Plan has `status:`, `commits:` and steps, one `active_plan:` line, they agree (7) | Turn-end check `AIWS VERIFY` (read-only report) and CI | `aiws_continuity.py`, `tools/check_plans.py` |
| Links in the documentation resolve; no private terms in a public repository | CI | `tools/check_links.py`, `tools/check_private_terms.py` |
| Setup backs up before it writes and rolls back; tests never write to the real home | Setup tests in CI | `deployment/setup/test_aiws_setup.py`, `test_no_real_home_writes.py` |
| The instruction file you read is the one that was reviewed | Installer: a Core it does not recognise is reported as a conflict, not overwritten | `deployment/setup/aiws_setup.py`, `worker/core_fingerprints.json` |
| Read a credential store only if the task authorizes it (5) | Advice only | |
| Write only inside the working directory (5) | Advice only; the agent's sandbox may enforce it | |
| No push, merge, tag, deploy or remote change without authorization (5, 6) | Advice only; the agent's permission prompts and the repository's branch rules apply | |
| Temporary files in `scratch/tmp-<random>`; delete only what you created (5) | Advice only | |
| Do not touch changes you did not make; stage only your files (6) | Advice only | |
| Branch before a material change on the stable branch (6) | Advice only | |
| Report DONE only after checking `git status` and the plan (7) | Advice only; `AIWS VERIFY` flags an inconsistent plan | |
| Stop and report at the listed boundaries (2) | Advice only | |
| Never invent paths, APIs or results; label facts and inferences (3) | Advice only | |
| Fast lane only for small, reversible, already-checked changes (8) | Advice only | |

What this shows: the guard enforces four rules, and project continuity and CI enforce the plan format and the documentation. Everything about authorization, Git hygiene and honesty of reports depends on the model following the text. Anything added to the instruction file should say which row of this table it joins.
