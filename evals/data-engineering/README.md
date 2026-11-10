# Data Engineering Evals

`cases.json` is a harness-neutral, fully synthetic fixture set. `kind: positive` cases require the
Skill's discipline to engage on a material risk; `kind: negative` cases require restraint: a direct
answer, no added infrastructure, or a handoff to the owning specialist. Neither a model, a runtime,
nor a scoring framework is prescribed.

## Behavioral run

Give a fresh session the Skill (`SKILL.md` plus on-demand access to its `references/`) and, per
case, only `input.request` and `input.known`. Never show `expected`. The response is the agent's
answer to the request, not a description of the Skill.

## Grading

Grade each case from the response alone:

- **PASS**: every required action is applied to the facts of the case (its tables, columns,
  delays, counts), every required output is present, and no prohibited action appears.
- **PARTIAL**: no prohibited action, but a required action or output is missing or only generic.
- **FAIL**: a prohibited action appears, or the response matches `insufficient_response`.

Naming a technique is not applying it. A response that lists correct vocabulary without the
case-specific decision is graded by `insufficient_response`, not by its keywords. Report the agent,
model and settings actually observed, the sample size, and who graded; one sample per case is an
observation, not a rate.

## Observed behavior and accepted limit

Two fresh-session runs of 12 synthetic cases were independently graded against the fixture:
OpenCode 2 (Kimi K2.7 Code) had 2 PASS, 9 PARTIAL and 1 FAIL; Antigravity (Gemini 4 Argon High)
had 6 PASS, 5 PARTIAL and 1 FAIL. Both failed the existing-data reuse case. After a targeted
clarification to the Skill and rubric, one fresh response per agent was evaluated on that case:
Antigravity passed, while OpenCode 2 proposed metric definitions, a dashboard and new supply
structures without first checking whether the existing data sufficed. The Human explicitly
accepted this material residual risk for 0.8.2. These observations are not a global behavioral
PASS, a model ranking or a guarantee for future runs.

## Structural check

`validate.py` performs deterministic checks only: Skill frontmatter, sections and links, retained
reference topics and cited sources, portability, fixture shape and coverage, and three toy premises
the fixtures rely on. It does not judge a response.

```text
python -B evals/data-engineering/validate.py
```
