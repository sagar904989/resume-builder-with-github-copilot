---
name: review-checklist
description: Checklist for design and code reviews of the Resume Builder. Use in Stage 3 and Stage 6.
---
# Review checklist

- [ ] Every FR and NFR maps to a component or a test
- [ ] Simple enough for a demo (no unnecessary services or layers)
- [ ] Input validation: required name and email, length limits, email format
- [ ] PII: no real data in code, tests or logs. Local data is git-ignored.
- [ ] Error handling: clear messages, no stack traces to the user
- [ ] PDF: selectable text, A4/Letter, overflow to page 2, special characters and long text
- [ ] Storage: safe writes, behaviour on missing or corrupt data
- [ ] Tests cover the acceptance criteria and the unhappy paths
- [ ] Code is typed, small, readable, and follows the instruction files
- [ ] Dependencies are minimal and pinned in requirements.txt