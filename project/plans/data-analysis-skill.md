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

## DONE

`main` is integrated locally with the canonical Skill at version `0.7.0`. Both distributions
are rebuilt and verified. Local clients are updated only through supported mechanisms and
are verified from new sessions. Any ChatGPT step is identified precisely, without claiming
installation. Remote push and ChatGPT account publication require separate Human action.
