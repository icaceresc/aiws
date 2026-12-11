# Archived evaluation campaigns

Closed experiments and release-acceptance evidence, moved out of the live `evals/` tree. They are kept as evidence, not maintained: their scripts were written for the old location and are not run by CI. Everything CI uses stays where it was (the Skill validators, `four-pillars/test_check_trace.py` with `check_trace.py` and `check_fixtures.py` and `fire-test/`, `aiws-09501/check_routing.py`, `aiews-09500/report-check-fixtures/`, `aiews-09400/s1-guards/`).

The previous path is listed so that older plans, release notes and reports that cite it can be resolved: replace the old prefix with `evals/archive/`. Git history follows the move (`git log --follow`). Two preserved traces that `evals/four-pillars/test_check_trace.py` replays stay in their old place: `evals/intelligent-routing/adaptive-routing/baseline-V.json` and `candidate-V.json`.

| Archived campaign (entry point) | Previous path | Files | What it is |
|---|---|---:|---|
| [`intelligent-routing/`](intelligent-routing/continuation-contract.md) | `evals/intelligent-routing/` | 140 | JP-AIWS-092-R — fixed continuation contract |
| [`four-pillars/core-excellence/`](four-pillars/core-excellence/README.md) | `evals/four-pillars/core-excellence/` | 42 | JP-AIWS-092 — CORE Excellence: corrections and behavioral evidence |
| `four-pillars/policy-hashes/` | `evals/four-pillars/policy-hashes/` | 9 | (no Markdown entry point) |
| `four-pillars/proposed/` | `evals/four-pillars/proposed/` | 12 | (no Markdown entry point) |
| [`four-pillars/jp092-corrective/`](four-pillars/jp092-corrective/README.md) | `evals/four-pillars/jp092-corrective/` | 3 | JP-AIWS-092 corrective mission — evidence |
| [`aiws-09201/`](aiws-09201/REPORT.md) | `evals/aiws-09201/` | 17 | JP-AIWS-09201-IMPLEMENT — Project Persistence Automation |
| [`aiews-09202-13/`](aiews-09202-13/REPORT.md) | `evals/aiews-09202-13/` | 3 | JP-AIEWS-09202-13 — Simple Agent Memory: informe de validación KISS |
| [`aiews-09301/`](aiews-09301/autonomy-test.md) | `evals/aiews-09301/` | 1 | JP-AIEWS-09301 — autonomy test: "Install AIEWS from this folder" |
| [`aiews-09302/`](aiews-09302/measurements.md) | `evals/aiews-09302/` | 5 | AIEWS 0.9.302: what AIEWS adds to a session, before and after |
