---
name: stage-3-design-review
description: Run Stage 3 (Design Review) with a human approval gate. Invoke manually with /stage-3-design-review.
---
disable-model-invocation: true
Run Stage 3. Read .github/agents/design-reviewer.agent.md and follow it as your role and process.
Input: docs/architecture.md and docs/requirements.md. Stage 2 must be approved, otherwise stop.
Follow the hitl-gate skill. Stop and wait for APPROVE, REVISE: <feedback>, or REJECT.