# Archived evaluation campaigns

Closed experiments and release-acceptance evidence, moved out of the live `evals/` tree. They are kept as evidence, not maintained: their scripts keep the bytes they had and were written for the old location, so to re-run one, check out the commit before the archive and run it from its old path; CI does not run them. Everything CI uses stays where it was (the Skill validators, `four-pillars/test_check_trace.py` with `check_trace.py` and `check_fixtures.py` and `fire-test/`, `aiws-09501/check_routing.py`, `aiws-09500/report-check-fixtures/`, `aiws-09400/s1-guards/`).

The previous path is listed so that older plans, release notes and reports that cite it can be resolved: replace the old prefix with `evals/archive/`. Git history follows the move (`git log --follow`). Two preserved traces that `evals/four-pillars/test_check_trace.py` replays stay in their old place: `evals/intelligent-routing/adaptive-routing/baseline-V.json` and `candidate-V.json`.

| Archived campaign | Previous path | Files | What it is and where the evidence is |
|---|---|---:|---|
| [`intelligent-routing/`](intelligent-routing/) | `evals/intelligent-routing/` | 138 | Fixed continuation contract and adaptive routing: [contract](intelligent-routing/continuation-contract.md), [evidence](intelligent-routing/evidence.md), [continuation evidence](intelligent-routing/continuation-evidence.md), [final evidence](intelligent-routing/final-evidence.md), [technical close-out](intelligent-routing/technical-closeout.md); the adaptive-routing experiment is in [`adaptive-routing/`](intelligent-routing/adaptive-routing/) |
| [`four-pillars/core-excellence/`](four-pillars/core-excellence/README.md) | `evals/four-pillars/core-excellence/` | 42 | CORE Excellence: corrections and behavioral evidence |
| [`four-pillars/policy-hashes/`](four-pillars/policy-hashes/) | `evals/four-pillars/policy-hashes/` | 9 | Hashes of the policies each campaign run used (text files, no entry document) |
| [`four-pillars/proposed/`](four-pillars/proposed/) | `evals/four-pillars/proposed/` | 12 | Proposed-policy run outputs (text files, no entry document) |
| [`four-pillars/jp092-corrective/`](four-pillars/jp092-corrective/README.md) | `evals/four-pillars/jp092-corrective/` | 3 | Corrective mission evidence |
| [`aiws-09201/`](aiws-09201/REPORT.md) | `evals/aiws-09201/` | 17 | Project Persistence Automation: [report](aiws-09201/REPORT.md), [final acceptance](aiws-09201/evidence/final-acceptance.md) |
| [`aiws-09202-13/`](aiws-09202-13/REPORT.md) | `evals/aiws-09202-13/` | 3 | Simple Agent Memory: validation report |
| [`aiws-09301/`](aiws-09301/autonomy-test.md) | `evals/aiws-09301/` | 1 | Autonomy test: "Install AIWS from this folder" |
| [`aiws-09302/`](aiws-09302/measurements.md) | `evals/aiws-09302/` | 5 | What AIWS adds to a session, before and after |

Names: on the AIEWS to AIWS rename (plan `jp-aiws-half`, step R1) the text and the folder names here were normalized to AIWS (`aiews-*` folders are now `aiws-*`). The original wording is in Git history before that commit (`git log --follow`).
