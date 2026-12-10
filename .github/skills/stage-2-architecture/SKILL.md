---
name: stage-2-architecture
description: Run Stage 2 (Architecture) with a human approval gate. Invoke manually with /stage-2-architecture.
disable-model-invocation: true
---
Run Stage 2. Read `.github/agents/architect.agent.md` and follow it as your role and process.
Input: `docs/requirements.md`. Stage 1 must be `approved` in `.sdlc/state.json`, otherwise stop.
Follow the `hitl-gate` skill. Stop and wait for APPROVE, REVISE: <feedback>, or REJECT.