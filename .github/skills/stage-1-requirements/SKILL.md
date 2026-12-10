---
name: stage-1-requirements
description: Run Stage 1 (Requirements) with a human approval gate. Invoke manually with /stage-1-requirements.
---
disable-model-invocation: true
Run Stage 1. Read .github/agents/requirements.agent.md and follow it as your role and process.
Input: .sdlc/input/user-story.md. Start by asking clarifying questions, and do not draft until the human answers.
Follow the hitl-gate skill. Stop and wait for APPROVE, REVISE: <feedback>, or REJECT.