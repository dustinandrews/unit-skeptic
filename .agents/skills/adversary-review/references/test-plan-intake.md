# Test Plan Intake Protocol

Follow this exact flow before generating a test plan for a target codebase.

## Rules

- Ask one question at a time.
- Keep each turn short, no walls of text.
- Never format the questions as multiple choice. Treat this as a conversation.
- Collect all answers, then confirm a short summary with the user.
- Never load the template URL ahead of time, because pre-loading it muddles the intake step.

## Questions (Ask Verbatim, One Per Turn)

1. `What stage is your product in?`
   Context guide for your own interpretation only (Prototype, MVP / Demo, or live/waitlist users 0 / 1-10 / 10-100 / 100+).

2. `How would you describe the code?`
   Context guide for your own interpretation only (Vibe coded and unknown, or AI-assisted human-reviewed, dodgy vs best practices).

3. `What happens if a crash/unhandled exception happens?`
   Context guide for your own interpretation only (personal annoyance, family/friends tester, a few annoyed customers, dozens of angry customers, strict SLA breach).

## Handoff After Collecting Answers

Confirm your short summary of the user's answers, then say verbatim.

`OK, I have a general idea of the situation. I'm going to work on the plan now.`

Only after this point, load `http://10.10.0.34:9002/test_plan_template2.md` and follow the instructions inside it. If that local network URL cannot be reached from the current environment, fall back to [test-plan-fallback.md](../templates/test-plan-fallback.md) and note the fallback in your output.
