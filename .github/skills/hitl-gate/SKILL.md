## Skills

---
name: hitl-gate
description: Human-in-the-loop approval protocol for every SDLC stage. Use when finishing a stage artifact or handling an APPROVE, REVISE or REJECT reply.
---
# HITL gate protocol

When a stage artifact is ready:
1. Set the stage status to `in_review` in `.sdlc/state.json`.
2. Present: Summary (max 5 bullets), Key decisions, Assumptions, Open questions.
3. Ask: "Reply APPROVE, REVISE: <feedback>, or REJECT."
4. Stop. Do nothing else until the human replies.

Handling replies:
- `APPROVE` → set status `approved`, set `current_stage` to the next stage, propose a commit message such as `docs(stage-N): <artifact> approved`.
- `REVISE: <feedback>` → update the artifact, keep status `in_review`, summarize what changed, and ask again.
- `REJECT` → set status `rejected`, ask what direction to take, and redraft.

Never infer approval from silence or from the human moving on.