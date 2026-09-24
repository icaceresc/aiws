# Semantic Data Dictionary Evals

`cases.json` is a harness-neutral fixture set. A future evaluator supplies a response to a case and checks its required actions, prohibited actions, and required outputs. It intentionally does not prescribe a model, runtime, transport, or scoring framework.

`validate.py` performs only deterministic structural checks: Skill frontmatter and sections, local reference links, forbidden deployment-specific terms, absence of selected cross-cutting governance instructions, and fixture shape and behavior coverage. It does not judge a model response.

Run from the repository root:

```text
python evals/semantic-data-dictionary/validate.py
```
