# unit-skeptic (internally adversary)

The test suite's adversary. `unit-skeptic` measures how well a test suite catches faults, not how many tests are green.

## What it is

AI (and hasty human) development loves to ship "1235 tests green", yet a green count is theatre if the suite catches few real regressions. `unit-skeptic` injects one realistic fault at a time into a clean, green codebase, runs the suite, and reports.

- a score = fraction of injected faults the tests caught
- a machine-readable list of escaping faults (`survivors.json`), the suite's actual blind spots
- which tests catch nothing (bad tests in `dead-tests.json`)

A suite that scores 23% catches 23% of realistic faults, regardless of how many green tests it has.

## It eats its own dog food

We ran `unit-skeptic` against its own test suite. The mutation target was `andy.py` (the LLM fault generator), and the subject suite was `unit-skeptic`'s own tests. Three terms matter when reading the numbers.

- caught (a "good" test), at least one test failed while that fault was injected. The suite did its job.
- escape (a "bad" blind spot), no test failed and the fault slipped through. That is a missed bug.
- score, the fraction of injected faults the tests caught, `caught / (caught + escapes)` (internally `killed / (killed + survived)`).

The tool generates faults two ways, and they are not equally demanding.

- The deterministic corpus makes simple mechanical edits, flipping one operator or boolean at a time (e.g. `==` into `!=`, `and` into `or`).
- The live LLM corpus ("Andy") asks a model to replace each code region with a subtle, realistic change a developer might make, producing faults that are harder for a test suite to notice.

The two corpora also differ in how many faults they inject, making raw scores across corpora non-comparable. What matters is what the richer corpus exposes about blind spots.

| corpus | valid faults injected | tests caught | score |
| --- | --- | --- | --- |
| deterministic (before hardening) | 13 | 12 | 0.92 |
| live LLM (realistic code edits) | 78 | 41 | 0.53 |
| deterministic (after S6 and S8 test fixes) | 14 | 14 | 1.00 |

Under the richer LLM corpus, 37 of 78 injected faults escaped because no test failed while that fault was present. Two clear blind spots stood out.

- Flipping the transport's `"POST"` to `"GET"` escaped. The tests checked that "the API key stays in the header", yet never asserted HTTP method, encoding, timeout, or endpoint.
- An `and` to `or` regression in the reply parser's dedupe and fenced-fallback path escaped; duplicates, empty strings, and unchanged snippets leaked through uncaught.

In plain terms, a suite showing 88 green tests still only caught about half of the realistic faults we injected into its own code. Hardening those gaps in Sprint 6 and Sprint 8 pushed the deterministic self-score on `andy.py` to 1.000 (14 caught, 0 escapes).

## Quick start

```bash
python -m adversary.cli score --subject /path/to/subject
```

Requires Python 3.12+, stdlib-only at runtime. For the live LLM corpus or live equivalence triage, set an OpenRouter key.

Subcommands are `score`, `equiv`, and `deadtests`. Each takes `--subject <dir>`.

## Live LLM corpus ("Andy")

The default `DeterministicMutator` flips operators (`==` and `!=`, `<` and `>=`, `and` and `or`). For more realistic faults, the `--mutator llm` driver ("Andy") is a blind, stateless LLM fault generator; its prompt is the enclosing function with the target region blanked, drawn from subject source only (never tests, coverage, verdicts, or survivors).

```bash
python -m adversary.cli score --subject /path/to/subject --mutator llm \
    --model openrouter/auto [--offline]
```

### Key configuration

Copy the example and fill in your key, or export it.

```bash
cp .env.example .env      # then edit .env
# or
export OPENROUTER_API_KEY=sk-or-...
```

The key travels only in the `Authorization` header, never in the prompt, request body, or surviving-fault output. `.env` is gitignored; commit `.env.example`, never `.env`.

## Score and verdicts

```text
score = caught / (caught + escapes)
```

(Internally the records carry `killed` and `survived`; "caught" = `killed`, "escapes" = `survived`.)

`error` (mutant did not parse or could not run) and `timeout` are excluded from the denominator; they are not valid faults. `score >= 0.8` is the acceptance threshold.

| verdict | meaning |
| --- | --- |
| `killed` -> caught | >=1 test failed with this fault injected (a good test caught it) |
| `survived` -> escape | all tests still passed; the fault slipped through (missed bug) |
| `error` | mutant invalid or un-runnable; excluded |
| `timeout` | suite exceeded wall clock; excluded |

## Scoring real, non-flat repos

By default `score` assumes a self-contained `src/` + `tests/` subject and runs pytest with the tool's own interpreter. Real repos often differ; tests may live under `src/tests`, and the subject may have its own virtualenv. Explicit flags relax those assumptions.

```bash
python -m adversary.cli score --subject /path/to/subject \
    --src-rel src/email_router \
    --tests-rel src/tests \
    --python /path/to/venv/bin/python \
    --max-workers 2 \
    --out survivors.json
```

`score` and `deadtests` scan all non-dunder `.py` modules under `--src-rel` by default, or one file when `--module <rel_path>` is passed.

## More

- `adversary equiv`, cheap mechanical first-pass triage of escaped faults into `equivalent`, `killable`, or `undecided` via two clean A/B code blocks sent to a JEV decision model (preventing equivalent-mutant false positives from hurting the score). Subject is read-only.
- `adversary deadtests`, flags tests that catch nothing (bad tests, corpus-qualified under the deterministic corpus).

See the per-command notes below for full usage.

---

## The Mutator adapter (swappable)

The core contract stays stable across fault generators.

- Site = `{module, start, end, text, kind}`, an atomic mutatable region (one operator or expression) with character offsets into the module source; `text` is `source[start:end]`.
- Replacement unit, each candidate from `mutate(site)` is the full replacement text spliced at `[start, end)`, `source[:start] + repl + source[end:]`. One site at a time; never whole-file diffs.
- Interface, `mutator.mutate(site) -> list[str]`.

Shipped implementations.
- `DeterministicMutator` (rule-based operator flips, `==`/`!=`, `<`/`>=`, `<=`/`>`, `and`/`or`; whole-token matching, deterministic, zero LLM cost).
- `LlmMutator` ("Andy"), blind, stateless LLM fault generator behind the same Protocol, with an injectable transport seam (live OpenRouter via stdlib urllib, key header-only; deterministic offline stub keeps CI key/network-free).

## Survivor triage, JEV equivalence (`adversary equiv`)

Escaped faults are either real blind spots (tests fail to catch a genuine behavior change) or equivalent mutants (syntactically different, behaviorally identical false positives). `adversary equiv` gives every escape a cheap mechanical first pass; it builds two clean A/B code blocks and asks the JEV decision model (`typesafe/jev-1.14`) whether they are equivalent.

```bash
adversary equiv --subject /path/to/subject --survivors survivors.json \
    [--out triage.json] [--confidence-cutoff 0.7] [--offline]
```

Each escape gets `"label"` in {`equivalent`, `killable`, `undecided`} plus a confidence in `[0,1]`. Subject source is read-only.

### A/B block builder

- Site inside a function produces Function A as the enclosing `def`-with-body, and Function B as the same function with the mutant `replacement` spliced at translated offsets (`start - func_start`, `end - func_start`).
- Site at module top level produces Function A as the enclosing statement block (or whole module if none).

The two blocks are clean, self-contained code blocks, never a diff.

### Decision seam and buckets

Triage calls one injectable `decide(state, questions) -> normalized answers`. The real implementation uses stdlib `urllib.request` to call OpenRouter Decisions API directly (`https://openrouter.ai/api/alpha/decisions`) with `OPENROUTER_API_KEY` sent only in the `Authorization` header. Tests and `--offline` use a deterministic stub with no network calls.

Bucketing thresholds live in `adversary/equiv.py`.

- high-confidence `equivalent` becomes `equivalent`
- high-confidence `different` becomes `killable`
- low confidence (or no valid answer) becomes `undecided`, never forced into one of the other two buckets.

`--confidence-cutoff` overrides the default `CONFIDENCE_CUTOFF` (0.7).

## Dead-test detection (`adversary deadtests`)

Flags tests that never catch a bug. A test's kill count is how many behavior-changing mutants (parsed, `killed`) it failed on across the corpus. A test with kill count 0 is bad (catches nothing).

```bash
adversary deadtests --subject /path/to/subject [--out dead-tests.json] [--module rel.py]
```

Output is a corpus-qualified JSON doc with `"corpus": "deterministic"`, total/dead/alive counts, and per-test `{test_id, kills, status, class, reason}` (dead first, stable order). Error/timeout mutants do not attribute. Subject is read-only.

## Modules

- `sites.py`, AST site enumeration (`Compare`, `BoolOp`, call args, constants) with exact character offsets.
- `mutators.py`, `Mutator` Protocol + `DeterministicMutator`.
- `runner.py`, green-gate oracle + per-mutant pytest run from a scratch shadow dir (the real repo is never modified; subject tree is mirrored into scratch and mutants load cleanly). Verdicts are mechanical.
- `scorer.py`, loop, score formula, survivors JSON.
- `equiv.py`, JEV equivalence triage, A/B block builder, decision seam, confidence bucketing, triage driver.
- `andy.py`, `LlmMutator`, blind LLM fault generator + transport seam + prompt builder / reply parser.
- `deadtests.py`, pure kill-aggregation + `run_deadtests` driver + mechanical class-region reasons.
- `cli.py`, `adversary score | equiv | deadtests --subject <dir> ...`.

## Dev

```bash
.venv/bin/python -m pytest -q -p no:cacheprovider   # 129 tests
```
