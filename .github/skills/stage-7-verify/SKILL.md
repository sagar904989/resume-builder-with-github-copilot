---
name: stage-7-verify
description: Run Stage 7 (Verification) with a human approval gate. Invoke manually with /stage-7-verify.
---
disable-model-invocation: true
Run Stage 7. Read .github/agents/verifier.agent.md and follow it as your role and process.
Input: docs/requirements.md. Stage 6 must be approved, otherwise stop.
Follow the hitl-gate skill. Stop and wait for APPROVE, REVISE: <feedback>, or REJECT.