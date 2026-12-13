# Fallback Test Plan Template

Use this template only when `http://10.10.0.34:9002/test_plan_template2.md` is unreachable after completing the 3 intake questions.

## Context Summary

- Product stage
- Code provenance and quality
- Crash and unhandled-exception impact

## Risk-Proportional Test Strategy

1. Critical failure paths
   Protect money, auth, data integrity, and customer-visible workflows first with deterministic unit and integration tests.

2. Regression traps from Adversary
   Turn every `killable` escape from `survivors.json` into a failing test before fixing or hardening the code.

3. Remove or upgrade bad tests
   Inspect every `dead` entry in `dead-tests.json` flagged as sibling redundancy (CASE B) or tautology assertions, and replace them with real behavioral checks.

4. Execution gate
   Run the full suite and `adversary score` before release, targeting `score >= 0.80` on critical modules.
