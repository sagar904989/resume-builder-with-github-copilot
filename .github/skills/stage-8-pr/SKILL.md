---
name: stage-8-pr
description: Run Stage 8 (PR description) with a human approval gate. Invoke manually with /stage-8-pr.
disable-model-invocation: true
---
Run Stage 8. Read `.github/agents/pr-author.agent.md` and follow it as your role and process.
Input: all `docs/*.md`. Stage 7 must be `approved`, otherwise stop.
Do not push, open or merge the PR. Follow the `hitl-gate` skill and wait for APPROVE, REVISE: <feedback>, or REJECT.