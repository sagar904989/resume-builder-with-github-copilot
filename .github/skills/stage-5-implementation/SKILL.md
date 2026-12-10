---
name: stage-5-implementation
description: Run Stage 5 (Implementation) one task at a time with human approval. Invoke manually with /stage-5-implementation.
---
disable-model-invocation: true
Run Stage 5. Read .github/agents/implementer.agent.md and follow it as your role and process.
Input: docs/impl-plan.md. Stages 1-4 must be approved, otherwise stop.
Implement only the next unblocked task, run its tests, then stop and wait for APPROVE, REVISE: <feedback>, or REJECT.