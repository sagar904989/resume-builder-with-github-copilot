---
name: doc-templates
description: Section templates for the SDLC documents (requirements, architecture, design review, impl plan, verification, PR). Use when creating any docs/*.md file.
---
# Document templates

- **requirements.md**: Overview, Personas, FR-n, NFR-n, Acceptance Criteria (Given/When/Then), Assumptions, Out of Scope, Open Questions.
- **architecture.md**: Context, Tech choices and rationale, Mermaid component diagram, Components, Data model, API endpoints, Data flow, Error handling, PII notes, Risks.
- **design-review.md**: Findings table (ID, Severity, Description, Recommendation), Agreed decisions, Required changes.
- **impl-plan.md**: Table with ID, Title, Depends on, Priority, Files, Test, Status.
- **code-review.md**: Summary, Findings (ID, Severity, File:line, Fix), Verdict.
- **verification.md**: Commands run, Acceptance criteria matrix, Known issues.
- **pr-description.md**: Title, Summary, Changes, Linked requirements, Testing, Risks, Reviewer checklist.

Every doc starts with a header: `Stage`, `Status`, `Date`, `Approved by`.
