---
artifact_id: plan_data_analysis_skill
artifact_version: 1
artifact_type: plan
owner: technical_orchestrator
status: completed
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
- ChatGPT: the Human uploaded the verified 0.7.0 OpenAI ZIP to the account. Codex's local cache of
  the account-created plugin then synced from 0.6.2 to 0.7.0, with five Skills. Its 19 Skill files
  match the verified package after line-ending normalization, and its logo is byte-identical.
  This is observed through Codex's sync, not a direct account read: Codex's plugin-management
  search could not access the private release. A ChatGPT fresh-conversation load was not observed.

## Workstation cleanup and closure (2026-10-28)

Roles were clarified by the Human. ChatGPT orchestrates through the plugin. Codex and Claude
Code orchestrate through the plugin or work through Worker Core. Antigravity is a Worker only,
with Worker Core and its adapter and no AIWS plugin or Skills.

- Antigravity: a fresh `agy` plan-mode session loaded Worker Core and the adapter. It discovered
  no AIWS Skill and nothing from the user skills directory. The Gemini CLI, Copilot CLI and
  opencode are not installed. No other link pointed at the AIWS junctions.
- With redundancy and the absence of other consumers demonstrated, the Human authorized removing
  the eight manual AIWS junctions, four under `~/.agents/skills` and four under `~/.claude/skills`.
  Each was re-verified as a junction to its repository Skill and removed with `cmd /c rmdir`.
  All 19 repository Skill files kept their hashes. The rollback manifest is kept in the ignored
  `scratch/da-001/`. Non-AIWS skills and links were untouched.
- Fresh Claude Code and Codex sessions each discovered exactly the five plugin Skills once and
  read the `data-analysis` reference. Orca is ready, Claude, Codex and Antigravity report ok, and
  the AIWS Skills come only from the plugins.
- Worker Core and adapters are unchanged. The bootstrap's Worker Core/Codex `CONFLICT` is Worker
  Core verbatim plus two lines that bind the adapter explicitly. That is a deliberate adaptation,
  not a functional incompatibility, and it was not modified.
- Left in place, inactive and outside scope: the retired generic `dist/ai-work-system/`, Claude's
  previous 0.6.2 plugin cache, and an earlier `scratch/` remediation copy. None is loaded, and
  removing any of them would require recursive deletion, which this cleanup did not authorize.

The Human authorized the normal push of `main`. With the state verified, the Orchestrator closes DA-001.

## DONE

`main` is integrated locally with the canonical Skill at version `0.7.0`. Both distributions
are rebuilt and verified. Local clients are updated only through supported mechanisms and
are verified from new sessions. Any ChatGPT step is identified precisely, without claiming
installation. Remote push and ChatGPT account publication require separate Human action.
