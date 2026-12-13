---
name: sdlc-orchestrator
description: Show SDLC status and run only the next pending stage, stopping at its approval gate. Invoke manually with /sdlc-orchestrator.
disable-model-invocation: true
---
# SDLC orchestrator

1. Read `.sdlc/state.json` and show a table: stage, name, status, artifact.
2. If the user only asked for status, stop after the table.
3. If any stage is `in_review`, remind the human to reply APPROVE, REVISE or REJECT for that stage. Do nothing else.
4. Otherwise find the first stage that is `pending` and whose previous stage is `approved`. Run that stage by following its skill at `.github/skills/stage-N-<name>/SKILL.md`, then stop at its gate.
5. Run at most one stage per invocation.
6. Never set a stage to `approved` yourself, and never skip or reorder stages.
7. If every stage is `approved`, say the workflow is complete.
