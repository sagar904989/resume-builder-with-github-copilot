# User Story: Simple Resume Builder (Demo)

## Context
A lightweight, standalone web app that lets a person build a resume by
filling in a form and download it as a professional PDF. This is a demo
build: single user, no login, runs locally. Stack: Python + FastAPI.

## Personas
- **Job Seeker (primary):** Wants to create and download a resume quickly,
  with no design skills and no account.
- **Recruiter (secondary, indirect):** Receives the exported PDF and wants
  a clean, consistent, easy-to-scan, ATS-parsable document.

## User Stories

### US-1: Create and edit a resume via a form
As a **job seeker**, I want to enter my resume details in a simple form
and save them, so that I can come back later and edit without retyping.

Sections: Personal info (name, email, phone, location, optional
LinkedIn/website), Summary, Work Experience (multiple entries), Education
(multiple entries), Skills.

### US-2: Export my resume as a PDF
As a **job seeker**, I want to download my resume as a PDF, so that I can
send it to recruiters.

As a **recruiter**, I want the PDF to be cleanly formatted with selectable
text, so that I can read it quickly and it parses correctly in ATS tools.

## Initial Acceptance Criteria (to be refined in Stage 1)
- AC-1: Given I open the app, when I fill the form and click Save, then my
  data is persisted and shown again after a restart/reload.
- AC-2: Given required fields (name, email) are empty, when I click Save,
  then I see a clear validation error and nothing is saved.
- AC-3: Given I can add and remove multiple Experience and Education entries.
- AC-4: Given a saved resume, when I click "Download PDF", then I get a
  PDF containing all my entered sections in a consistent layout.
- AC-5: Given the PDF is opened, then text is selectable (not an image) and
  fits a standard page size (A4/Letter), overflowing cleanly to page 2.

## Constraints
- Python + FastAPI; runs locally with a simple setup (pip install and run).
- No authentication, single user, demo scale.
- Resume data is PII: no real personal data in tests, fixtures or logs.

## Out of Scope (for now; candidates for later)
- Multiple templates / themes
- AI content suggestions, ATS scoring
- Import from LinkedIn / existing resume
- User accounts, multi-user, cloud deployment
- DOCX export, recruiter-facing features