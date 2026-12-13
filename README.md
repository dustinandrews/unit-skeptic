# unit-skeptic (internally adversary)

The test suite's adversary. `unit-skeptic` measures how well a Python test suite catches real faults, not how many green tests it prints.

## Why it exists

AI coding tools often ship suites boasting hundreds of passing tests. A green count means little if bugs slip through untouched. `unit-skeptic` injects one fault at a time into a clean codebase inside an isolated scratch copy, runs `pytest`, and reports three concrete outputs.

- Score, the fraction of valid injected faults the suite caught (`caught / (caught + escapes)`)
- Escaping faults in `survivors.json`, your suite's exact blind spots
- Bad tests in `dead-tests.json`, tests that catch zero faults along with mechanical reasons

The original repository is never modified.

## Run the 15-second demo

Clone the repo and run the included demo against `guineapig`, a small pricing package with 29 boundary tests and 4 intentionally useless tests. Requires Python 3.12+ and `pytest`.

```bash
git clone git@github.com:dustinandrews/unit-skeptic.git
cd unit-skeptic
./demo.sh
```

`./demo.sh` scores `guineapig` with the deterministic mutator and runs `deadtests` to flag the 4 weak tests in `guineapig/tests/test_weak.py`.

## Install and CLI usage

Install the package locally in editable mode.

```bash
python3 -m pip install -e ./adversary
```

Core subcommands.

1. Score a Python project

```bash
adversary score --subject /path/to/repo --src-rel src --tests-rel tests
```

Useful flags include `--python /path/to/venv/bin/python` for external virtualenvs, `--module pkg/mod.py` to score one file, `--max-workers 4` for parallel runs, `--out path.json`, and `--mutator llm --model openrouter/auto` when `OPENROUTER_API_KEY` is set.

2. Flag tests that catch nothing

```bash
adversary deadtests --subject /path/to/repo --src-rel src --tests-rel tests
```

3. Triage escaped faults for equivalence

```bash
adversary equiv --subject /path/to/repo --survivors survivors.json [--offline]
```

## Dogfood results on unit-skeptic itself

We ran `adversary` against its own `andy.py` module before and after hardening the suite.

| Corpus | Valid faults | Caught | Score |
| --- | --- | --- | --- |
| Deterministic before hardening | 13 | 12 | 0.923 |
| Live LLM ("Andy") before hardening | 78 | 41 | 0.526 |
| Deterministic after S6 and S8 test fixes | 14 | 14 | 1.000 |

## Reusable agent skill

This repository ships a reusable coding-agent skill at `.agents/skills/adversary-review/`. It combines three checks into one repeatable review.

- Mechanical preflight via `scripts/preflight_audit.py` (`TECH_STACK.md`, `.env` and secret hygiene, baseline test status)
- Software engineering audit against `references/constitution-checklist.md`
- Conversational test-plan intake (`references/test-plan-intake.md`) paired with `adversary score` and `adversary deadtests`

Install into another project or your global skills directory by copying the folder.

```bash
cp -r .agents/skills/adversary-review /path/to/your-repo/.agents/skills/
# or install globally
cp -r .agents/skills/adversary-review ~/.agents/skills/
```

## Paid code and test review for owners

> "I paid someone to vibe code me a ... and I have no idea if it's any good."

If you are a non-technical owner or founder sitting on an AI-built or contractor-built app and want an honest, plain-English audit of code quality, hidden risk, and test reliability, email `dustin@madeforowners.com`.

## Repository layout

- `adversary/`, the `adversary` CLI package and test suite
- `guineapig/`, sample subject with known weak tests for demos and integration tests
- `.agents/skills/adversary-review/`, reusable agent skill (`SKILL.md`, checklists, templates, audit script)
- `specs/`, sprint specs and review history
- `research/`, early prototypes and spikes

Full CLI and internals documentation lives in [adversary/README.md](adversary/README.md).
