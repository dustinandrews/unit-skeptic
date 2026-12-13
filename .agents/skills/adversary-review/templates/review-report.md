# Adversary Code and Test Review Report

## Summary

| Field | Result |
| --- | --- |
| Target repository | `<path or url>` |
| Overall verdict | `PASS / NEEDS WORK / FAIL` |
| Mutation score | `<score> (caught=<K>, escapes=<S>, error=<E>, timeout=<T>)` |
| Bad tests (0 kills) | `<dead> of <total> (corpus=<corpus>)` |
| Constitution blockers | `<count>` |

## Constitution Audit

| Principle | Status | Evidence |
| --- | --- | --- |
| I. Lean Development | `PASS / FAIL` | `<files or note>` |
| II. Single Responsibility | `PASS / FAIL` | `<files or note>` |
| III. Library-First | `PASS / FAIL` | `<files or note>` |
| IV. CLI Interface | `PASS / FAIL` | `<files or note>` |
| V. Test-First | `PASS / FAIL` | `<files or note>` |
| VI. Integration Testing | `PASS / FAIL` | `<files or note>` |
| VII. Observability | `PASS / FAIL` | `<files or note>` |
| VIII. Documented Tech Stack | `PASS / FAIL` | `<TECH_STACK.md status>` |
| IX. No Secrets in Git | `PASS / FAIL` | `<.gitignore and scan result>` |
| X. MVP Focus | `PASS / FAIL` | `<note>` |
| XI. Battle-Tested Deps | `PASS / FAIL` | `<note>` |
| XII. K.I.S.S. | `PASS / FAIL` | `<note>` |
| XIII. One Thing at a Time | `PASS / FAIL` | `<note>` |
| Quality Gates and Error Handling | `PASS / FAIL` | `<suite + coverage + fail-loud check>` |

## Top Escaping Faults (Blind Spots)

List each escaping fault from `survivors.json` (triaged by `equiv` when available) with file path, offset, original code, and escaping replacement.

## Bad Tests (Zero Kills)

List `dead` entries from `dead-tests.json` along with their mechanical `reason` (corpus poverty vs sibling redundancy).

## Test Plan and Priority Fixes

Summarize the product stage, code risk, failure impact from intake, and the concrete ordered fixes.

## Need a Human Expert Review

If you paid someone to build or vibe-code this app and want an experienced engineer to audit the architecture, fix test blind spots, and harden production reliability, email `dustin@madeforowners.com`.
