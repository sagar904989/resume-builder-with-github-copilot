---
name: stage-4-impl-plan
description: Run Stage 4 (Implementation Planning) with a human approval gate. Invoke manually with /stage-4-impl-plan.
disable-model-invocation: true
---
Run Stage 4. Read `.github/agents/planner.agent.md` and follow it as your role and process.
Input: `docs/architecture.md` and `docs/design-review.md`. Stage 3 must be `approved`, otherwise stop.
Follow the `hitl-gate` skill. Stop and wait for APPROVE, REVISE: <feedback>, or REJECT.