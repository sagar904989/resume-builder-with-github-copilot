---
Stage: 1
Status: approved
Date: 2026-12-10
Approved by: Human
---

# Requirements

## Overview

The Resume Builder is a lightweight, standalone FastAPI web app that allows a
single local user to create, edit, save, and download a professional resume
without an account or design expertise.

## Personas

| Persona | Need | Priority |
|---|---|---|
| Job seeker | Create and update resume data quickly, save it locally, and export a PDF | Primary |
| Recruiter | Receive a clean, consistent, selectable-text PDF that is easy to scan and parse | Secondary |

## Functional Requirements

| ID | Requirement |
|---|---|
| FR-1 | The app shall provide a form for Personal Information, Summary, Work Experience, Education, and Skills. |
| FR-2 | Personal Information shall support name, email, phone, location, and optional LinkedIn and website fields. |
| FR-3 | Work Experience shall support company/employer, title/role, start date, end date, and description. |
| FR-4 | Education shall support institution, degree, field of study, start date, and end date. |
| FR-5 | The user shall be able to add and remove multiple Work Experience entries. |
| FR-6 | The user shall be able to add and remove multiple Education entries. |
| FR-7 | Saving shall require name and email, validate their formats where applicable, and persist the complete resume locally across app restarts and reloads. |
| FR-8 | The app shall restore the saved resume when the app is reopened or reloaded. |
| FR-9 | The user shall be able to edit all saved resume fields. |
| FR-10 | The user shall be able to delete the complete saved resume. |
| FR-11 | The app shall expose a Download PDF action for the saved resume. |
| FR-12 | PDF output shall use one fixed professional template and contain all entered resume sections. |
| FR-13 | PDF output shall support A4 and Letter page sizes, with A4 as the default. |
| FR-14 | PDF text shall be selectable rather than rendered as an image. |

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | The app shall run locally using Python 3.11+ and FastAPI. |
| NFR-2 | Setup shall be achievable through a one-command installation process. |
| NFR-3 | The app shall support current Chrome, Microsoft Edge, and Safari browsers. |
| NFR-4 | On a standard laptop running locally, the form shall load in less than 1 second. |
| NFR-5 | On a standard laptop running locally, the save operation shall complete in less than 500 milliseconds. |
| NFR-6 | On a standard laptop running locally, PDF generation and download for a 1-2 page resume shall complete in less than 3 seconds. |
| NFR-7 | The persisted resume data shall remain below a 25 MB application-data limit. |
| NFR-8 | Resume PII shall not be included in test fixtures or application logs. |
| NFR-9 | The app shall provide a mechanism to delete persisted resume PII. |
| NFR-10 | The PDF shall use a consistent layout and fit A4 or Letter pages, with clean overflow to additional pages. |
| NFR-11 | The demo shall support one local user and require no authentication. |

## Acceptance Criteria

| ID | Given | When | Then |
|---|---|---|---|
| AC-1 | The app is open and form data is valid | The user clicks Save | The complete resume is persisted and is shown again after reload or restart |
| AC-2 | Name or email is empty | The user clicks Save | A clear validation error is shown and no resume data is saved |
| AC-3 | The resume is saved | The user adds or removes Experience or Education entries | The saved resume reflects the changed entries |
| AC-4 | A saved resume exists | The user deletes the complete saved resume | The resume data is removed and the form is reset |
| AC-5 | A saved resume exists | The user clicks Download PDF | A PDF is downloaded using the fixed layout and containing all entered sections |
| AC-6 | A downloaded PDF is opened | The text is inspected | Text is selectable and fits A4 or Letter, overflowing cleanly to page 2 or later |
| AC-7 | Email or LinkedIn/website format is invalid | The user clicks Save | A clear format validation error is shown and no resume data is saved |

## Assumptions

- Resume persistence shall use local file storage, to be decided in Stage 2.
- "Save" creates or updates the single demo resume.
- A4 is the default PDF page size; Letter remains available.
- Common browser and OS behavior is sufficient for the local demo.
- The 25 MB limit applies to all persisted resume application data.

## Out of Scope

- Multiple templates or themes
- AI content suggestions or ATS scoring
- LinkedIn or existing-resume imports
- User accounts and multi-user support
- Cloud deployment
- DOCX export
- Recruiter-facing features
- Any external data retention or synchronization
- Photo/image upload
- Multiple languages or localization
- Sharing or emailing from the app
- Database server; local file storage only

## Open Questions

- No open questions remain.
- The delete button shall appear in the form footer and require confirmation
  before deletion.
- Experience and Education end dates shall provide a "Present" option for
  current roles or studies.
- No backup behavior is required for the demo.