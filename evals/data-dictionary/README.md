# Data Dictionary Evals

`cases.json` is a harness-neutral fixture set. A future evaluator supplies a response to a case and checks its required actions, prohibited actions, and required outputs. It intentionally does not prescribe a model, runtime, transport, or scoring framework.

`validate.py` performs only deterministic structural checks: Skill frontmatter and sections, local reference links, forbidden deployment-specific terms, absence of selected cross-cutting governance instructions, and fixture shape and behavior coverage. It does not judge a model response.

Run from the repository root:

```text
python evals/data-dictionary/validate.py
```

Mutation checks: `python -B evals/data-dictionary/test_validator.py`. These verify that selected deletions, inversions, broken links and invalid fixtures are rejected; exact-clause anchors are intentionally brittle and do not prove semantic correctness or agent behavior. Update anchors only after reviewing the meaning of an intentional wording change.

The mutation suite removes every registered guard and appends three explicitly recognized contradictory claims. This limited denylist may miss paraphrases or contradictions elsewhere and may reject quoted examples of those exact claims; manual semantic review and behavioral evaluation remain necessary. CI command: `python -B evals/data-dictionary/test_validator.py`.
