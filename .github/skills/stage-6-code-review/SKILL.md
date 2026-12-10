---
name: stage-6-code-review
description: Run Stage 6 (Code Review) with a human approval gate. Invoke manually with /stage-6-code-review.
disable-model-invocation: true
---
Run Stage 6. Read `.github/agents/code-reviewer.agent.md` and follow it as your role and process.
Input: `src/`, `tests/` and `docs/architecture.md`. Stage 5 must be `approved`, otherwise stop.
Follow the `hitl-gate` skill. Stop and wait for APPROVE, REVISE: <feedback>, or REJECT.