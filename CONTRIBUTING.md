# Contributing

## Scope

This repository contains a host-neutral Agent Skill, its core schemas, validation scripts, tests, examples, and public datasets. It does not contain host adapters, model-specific runners, or process logs.

## Before a change

1. State the user task the change serves.
2. Check whether a schema, validator, test, or linter can enforce the rule.
3. Do not add a rule to prose if a check can enforce it.
4. Do not add process records, run logs, or one-off experiment files.

## Language and style

- Write all product text in English.
- Use ASD-STE100 principles: short sentences, active voice, simple tenses, one instruction per sentence.
- Use the terms in `skills/evaluation-dataset-builder/references/definitions.md`.
- Keep procedural sentences at 20 words or fewer. Keep descriptive sentences at 25 words or fewer.
- Do not add host names, model names, vendor names, local paths, dates, run IDs, or commit SHAs.
- Do not add code comments or docstrings. Make the code explain itself.
- Keep code and JSON data in English.

## Skill changes

The skill package must contain exactly the approved files. If you add or remove a reference, update these files together:

- `skills/evaluation-dataset-builder/SKILL.md`
- `scripts/validate_skill.py`
- `.github/workflows/package-release-candidate.yml`
- the tests that assert the package file set

Keep `SKILL.md` under 500 lines.

## Schema changes

- Use JSON Schema Draft 2020-12.
- Keep `$id` inside the package namespace.
- Update every producer, consumer, example, test, and shipped copy.
- Add a regression test for the new constraint.
- Do not silently change a released contract. Use a new version.

## Tests

Run:

```bash
python scripts/validate_skill.py
python scripts/check_docs.py --strict
python scripts/check_code_style.py
python -m unittest discover -s tests -p "test_*.py" -v
```

A fix needs a regression test that fails before the fix. Cover boundaries and failure paths.

## Version and release

- `VERSION`, the skill frontmatter, and the changelog must agree.
- A breaking change gets a new minor version before 1.0.0.
- Do not rewrite Git history.
- Do not commit generated reports or test output.

## Pull requests

Describe:

- the user problem;
- the change;
- compatibility impact;
- checks run;
- checks not run, and why.
