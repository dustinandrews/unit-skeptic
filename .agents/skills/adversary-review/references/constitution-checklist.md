# Software Constitution Audit Checklist

Evaluate the target repository against each principle below. Mark each item PASS, FAIL, or N/A with exact file paths and evidence.

## Core Principles

1. Lean Development (Principle I)
   - Zero unused code, unused assets, or unused dependencies.
   - Simplest working design for today's problem; no premature interfaces, factories, or DI without a second concrete variant.
   - Aggressive MVP scoping; prefer deletion over addition.

2. Single Responsibility Top to Bottom (Principle II)
   - Each module, class, and function has one clear job.
   - Flag `misc`, `util`, or `common` files lacking documented justification.

3. Library-First (Principle III)
   - Core features live in self-contained, independently testable modules with a clear purpose.

4. CLI Interface (Principle IV)
   - Libraries expose functionality via CLI using stdin/args to stdout and errors to stderr, supporting human-readable and JSON output.

5. Test-First / TDD Discipline (Principle V)
   - Automated tests cover business logic and fail meaningfully when faults are injected.

6. Integration Testing (Principle VI)
   - Integration or contract tests exist for library boundaries, inter-service calls, and shared schemas.

7. Observability (Principle VII)
   - Text I/O debuggability, structured logging where needed, and `MAJOR.MINOR.PATCH` semantic versioning.

8. Documented Technology Stack (Principle VIII)
   - `TECH_STACK.md` exists at repo root and documents language(s), build system, key dependencies, deployment target, and allowed licenses.
   - If undocumented, flag as a blocker and ask the user to confirm the stack rather than guessing.

9. Never Commit Secrets to Git (Principle IX)
   - `.env` is in `.gitignore`, no `.env` or credential files are tracked, and no secret keys appear in source code.

10. MVP Focus (Principle X)
    - Explicit scope and failure criteria; no speculative future-proofing.

11. Battle-Tested Over Build-From-Scratch (Principle XI)
    - Proven MIT/Apache/BSD dependencies where appropriate instead of reimplementing solved plumbing; avoid viral GPL dependencies unless approved.

12. K.I.S.S. Principle (Principle XII)
    - Minimal complexity; no unneeded abstractions or ceremony.

13. One Thing at a Time (Principle XIII)
    - Focused feature slices shipped one at a time.

## Quality Gates and Error Handling

- Automated test suite passes 100% with at least 80% coverage where measurable, and catches real injected faults (`adversary score >= 0.80`).
- Documentation reflects current user-facing commands and counts.
- Errors fail fast and fail loud to stderr with full context, never silently swallowed.
- Prototype-level auth/compliance stubs are acceptable only when documented as prototype stage.
