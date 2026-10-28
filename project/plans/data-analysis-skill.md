---
artifact_id: plan_data_analysis_skill
artifact_version: 1
artifact_type: plan
owner: technical_orchestrator
status: awaiting_closure
---

# DA-001 — Data Analysis Skill v0

## Authorized contract

The Human authorized integrating an externally prepared `data-analysis` candidate
(descriptive analytics and BI: grain, metric contracts, filter semantics, source reuse;
"a single source of truth is a governed meaning and lineage, not one physical table")
in an isolated branch. The integration had to respect repository conventions, complement
Model Development and Semantic Data Dictionary, keep packaging architecture and checks
intact, evaluate the seven fixtures behaviorally, and run a read-only pilot on a real BI
workbook. After review, the Human approved canonical adoption with known limitations,
plugin version `0.7.0`, local integration into `main` without push, and local client
updates through supported CLI mechanisms. Worker Core stays unchanged.

## Decisions

- The candidate's content is preserved. The OpenAI builder requires a real `references/`
  directory, so workflow steps 3–6 moved verbatim into
  `references/analytical-contract-and-source-model.md` instead of relaxing the builder.
- The validator mirrors peer validators and retains every candidate check.
- The Orchestrator routes descriptive analytics, BI, metric definitions and analytical
  source models here; analysis that serves a model's development stays with Model Development.
- After evaluation, one sentence was added: when scored-population and observed-label
  rankings coexist, define each, its valid metrics, and which one every view uses.

## Evidence

- Structural: all five Skill validators, both builds and package verification pass on
  Python 3.9 and 3.13; the OpenAI ZIP hash was identical across both. Six deliberate
  validator mutations each failed for the expected reason.
- Behavioral fixtures (n = 1 per arm, Sonnet, no tools; the Skill arm received a condensed
  paraphrase, not the packaged files): with Skill 6 PASS / 1 PARTIAL; without Skill
  (but with Worker Core) 4 PASS / 3 PARTIAL; no FAIL. An independent reviewer re-graded to
  identical totals and judged discrimination weak: only the empty/one-class QA case is a
  fair improvement. In the observed-versus-scored case the baseline was substantively
  stronger, and both arms omitted the observed-label ranking (still PARTIAL after the fix).
- Real-data pilot (read-only; workbook, data, target and model untouched, verified by Git
  status and timestamps): five workbook sources on one person × period detail source were
  inventoried. The detail was reused; two aggregates were kept for correctness (rank and
  statistical metrics, event windows). One aggregate duplicates another source row for row,
  and one would be removable only after an upstream observed-label decile is added, which
  is a pipeline change needing a Human gate. The Skill surfaced two coexisting decile
  rankings with different defaults and confirmed unknown outcomes were excluded from
  denominators. The independent review spot-checked the counts and the duplication. It
  also found the pilot labelled one source "eliminable" without the filter-behavior
  reconciliation its own rule requires.

## Known limitations accepted at adoption

The fixtures did not exercise the packaged files. Their discrimination versus baseline is
weak, with a single sample per case and an author-grader re-audited only once. The pilot
did not render or interact with the dashboard, measure performance, or reconcile every
aggregate row. Model Development's "analytical notebooks" trigger can still overlap with
descriptive EDA. Further improvement must come from evidence in real projects.

## Integration and client update evidence (2026-10-28)

- `main` was fast-forwarded locally to the adoption commit; it is not pushed. `worker/` is unchanged.
  Packages were rebuilt from LF checkout bytes equal to the Git blobs. Package hashes: OpenAI
  `cc6638380837a009dbfedd7e639dd06d6dd6241b86bc0e1f3ad0fbb0db93ac54` (21 files; identical to the pre-commit
  build), Claude `3a07841f6a6d4e540b07fe17b9796a347be78ced271e7f6cfef227d7fe83705b` (22 files). Strict
  Claude plugin and marketplace validation passed, and the Windows bootstrap suite passed 50 assertions.
- Claude Code: `claude plugin marketplace update aiws-local`, then `claude plugin update`, took the
  install from 0.6.2 to 0.7.0 (user scope, enabled). The installed cache matches the package
  byte for byte (22/22), and `plugin details` lists five Skills. A new headless session in plan mode
  listed the five `ai-work-system:` Skills, loaded `data-analysis` and quoted it verbatim.
- Codex: this profile had no AIWS plugin. Codex saw four AIWS Skills through manual junctions
  in the user skills directory. By Human decision, the documented bootstrap
  (`-Mode Install -Agents Codex -CodexPlugin`) installed `ai-work-system@aiws-local` 0.7.0, enabled.
  The installed cache matches the package byte for byte (21/21), and only the `aiws-local`
  marketplace and plugin blocks were added to the Codex configuration. A new `codex exec` read-only
  session loaded the five plugin Skills from the 0.7.0 cache and quoted `data-analysis`.
  It also listed the four junction copies, a duplication that is pending a Human decision.
- Worker Core, both environment adapters, Claude settings and Codex `AGENTS.md` kept their hashes.
  The bootstrap's pre-existing Worker Core/Codex `CONFLICT` was reported only, never overwritten.
- Orca 1.4.240 runtime is ready. Claude, Codex and Antigravity report status ok, and Orca lists
  `data-analysis` from the Claude plugin.
- ChatGPT: not installed by this mission. A local Codex cache of the account-created plugin
  shows 0.6.2 (dated 2026-10-26) with a platform overlay. This is inference about the account,
  not a direct account read. The verified 0.7.0 OpenAI ZIP is ready for the Human's account
  update. Account installation and a fresh-conversation load must be observed separately.

## DONE

`main` is integrated locally with the canonical Skill at version `0.7.0`. Both distributions
are rebuilt and verified. Local clients are updated only through supported mechanisms and
are verified from new sessions. Any ChatGPT step is identified precisely, without claiming
installation. Remote push and ChatGPT account publication require separate Human action.
