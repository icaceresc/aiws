# Orchestrator loop in Orca

How a Project Orchestrator works when the [Strategic Companion](strategic-companion.md) launches it in Orca. The Orchestrator is an Orca worker with one mission and one Job Packet (JP). Commands are from Orca 1.4.265; `orca skills get orchestration` and `--help` own the exact syntax.

1. **Receive the JP.** It arrives as the dispatch spec. Read it and the repository's `project/context.md` and active plan; do not reinterpret the objective, scope or authority.
2. **Record before code.** Write `project/plans/<mission>.md` (objective, `status: active`, `commits:`, steps with `- [ ]`) and set `active_plan:` in `project/context.md`. For a repository, create a change branch first (Worker Core section 5).
3. **Gate 1: design.** Send the design (approach, file ownership, routing, risks, checks) to the Companion with `orca orchestration ask --from <you> --question "<design>"` and end the turn; Orca wakes you with the answer. Do not write code before it is approved when the JP asks for the gate.
4. **Spawn Workers** with explicit ownership: `orca orchestration worker-start --spec-file <packet> --worktree current|new-child --agent <a> --model <m> --effort <e>`. Choose setup with the [Smart Routing table](worker-routing.md#smart-routing-table) and its Orca slugs and flags, maintained in the AIEWS repository, in [smart-routing.md](https://github.com/icaceresc/aie-ws/blob/main/deployment/orca/smart-routing.md), record requested vs. effective settings. Parallel writers get disjoint files in the packet and never `git add -A`; they stage by path. Use `--model` with `--effort`; neither combines with `--terminal` reuse.
5. **Wait.** Orca wakes you when a Worker finishes or asks; do not poll or sleep-loop. Answer a Worker's `ask` yourself within the JP, or escalate it as your own `ask`.
6. **Verify evidence.** Read diffs, run the acceptance checks, check the Worker's tool trace for any prohibited action (sandbox bypass, access outside the packet), re-read the plan and `git status`. A Worker report is evidence, not acceptance. Allow at most two correction cycles per defect; then report.
7. **Gate through `ask`.** Every A2 decision, change of plan, failed critical check or A3 question goes to the Companion with problem → evidence → option → impact. The Orchestrator never handles bot items and never asks the Human directly.
8. **Usage or quota limit.** Before stopping, write the plan: `status: active`, completed steps `- [x]` with evidence, remaining steps `- [ ]`, authorizations that still apply, phrased for whoever continues; commit it if commits are authorized.
9. **Finish.** Run the DONE checks from the repository (`git status`, `git log --stat`, plan and context agree), release the Workers, and send exactly one `worker_done`:
   `orca orchestration send --from <you> --type worker_done --subject "<status>" --body "<what was done. what was found. what is left.>" --task-id <t> --dispatch-id <d> --outcome succeeded|failed`.
   The body is three sentences; the detailed report, in the language the JP asks, goes in the report path or the plan. Use `--outcome failed` if the work is not done; never hide failure in prose.

Long text on Windows: pass JP and packets with `--spec-file` and `--question` through a shell that keeps quotes intact (Bash with `"$(cat file)"`), never a multi-line argument from PowerShell 5.1.
