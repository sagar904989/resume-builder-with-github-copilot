# Resume Builder – Agentic SDLC

## Workflow contract (applies to every agent)
- Work follows 8 stages tracked in `.sdlc/state.json`. Never skip or reorder stages.
- HITL RULE: After producing a stage artifact you MUST:
  1. Set that stage's status to `in_review` in `.sdlc/state.json`.
  2. Present a short summary, key decisions, assumptions, and open questions.
  3. STOP and ask the human to reply `APPROVE`, `REVISE: <feedback>`, or `REJECT`.
  4. Only on `APPROVE`: set status to `approved`, advance `current_stage`, and propose the commit message.
- Never mark a stage approved on your own. Never infer approval from silence.
- If requirements are ambiguous, ask questions instead of guessing.

## Conventions
- Artifacts live in `docs/` as Markdown. Use the templates in `.github/skills/doc-templates/`.
- Do not write to `src/` or `tests/` before stage 5.
- Never commit secrets. Treat resume data as PII: no real personal data in fixtures or logs.