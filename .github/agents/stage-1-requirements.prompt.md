```markdown
agent: requirements
description: Run Stage 1 (Requirements) with human approval gate
Begin Stage 1. Read #file:.sdlc/input/user-story.md and start with clarifying questions.

**`.github/hooks/hitl-gate.json`**
```json
{
  "version": 1,
  "hooks": {
    "preToolUse": [
      {
        "type": "command",
        "bash": "./scripts/gate-check.sh",
        "timeoutSec": 10
      }
    ]
  }
}
