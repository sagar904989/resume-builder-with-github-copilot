# Resume Builder Requirements

**Stage:** 1 - Requirements  
**Status:** approved  
**Date:** 2026-12-11  
**Approved by:** Human

## Overview

The Resume Builder is a lightweight, standalone demo web application for creating and exporting one resume. It is implemented with Python and FastAPI, runs locally on `127.0.0.1`, requires no authentication, and serves a single user. The primary workflow is to enter resume details, save them to local disk, reload or restart the app without losing the data, and download a printable PDF.

The PDF is a fixed, ATS-friendly, single-column resume with selectable text. Exported text uses basic Latin characters only.

## Personas

| Persona | Goals | Constraints |
|---|---|---|
| Job seeker | Enter resume details quickly and download a professional PDF | No account or design expertise |
| Recruiter | Receive a clean, consistent, readable document | PDF text must be selectable and easy to parse |

## Functional Requirements

| ID | Requirement |
|---|---|
| FR-1 | The app shall provide Personal Info fields for name, email, phone, location, LinkedIn, and website. Name and email are required. |
| FR-2 | The app shall provide an optional multi-line Summary field limited to 2,000 characters. |
| FR-3 | The app shall provide a Skills field as one comma-separated text field limited to 1,000 characters. |
| FR-4 | The app shall provide add/remove controls for multiple Work Experience entries. |
| FR-5 | Each Work Experience entry shall support company, job title, start date, end date, "I currently work here", and an optional plain-text description limited to 2,000 characters. Company, title, and start date are required. End date is required unless "I currently work here" is selected. Description line breaks shall be preserved in the PDF. |
| FR-6 | The app shall provide add/remove controls for multiple Education entries. |
| FR-7 | Each Education entry shall support institution, degree, field of study, start date, and end date. Institution, degree, and start date are required; field of study and end date are optional. |
| FR-8 | The app shall keep one empty Work Experience row and one empty Education row available. Removing the last row shall leave one empty row. Fully blank rows shall be ignored on Save. A partly filled row shall be validated as an entry and must satisfy all required-field rules. |
| FR-9 | The app shall validate the complete form and save only when validation succeeds. Fully blank rows are excluded before validation; partially filled rows are validated. |
| FR-10 | On successful Save, the app shall update the single resume and show a short "Saved" message. |
| FR-11 | The app shall provide no autosave and no draft or multi-resume support. |
| FR-12 | Removing an entry shall update the form immediately but shall save that removal only when Save is clicked. |
| FR-13 | The app shall provide one "Clear Resume" action in the form footer. The action shall require browser confirmation, delete the saved resume file (including an unreadable file), and reset the form. If no resume is saved, it shall only reset the form. |
| FR-14 | The app shall download the saved resume as `resume.pdf` through a "Download PDF" button. The PDF shall reflect the last saved resume, not unsaved form edits. |
| FR-15 | The PDF shall use A4 portrait size, 20 mm margins, a fixed single-column layout, one standard sans-serif font, black text, and a thin line under section headings. |
| FR-16 | The PDF shall order content as: name, contact line, Summary, Skills, Work Experience, Education. |
| FR-17 | The PDF shall omit empty optional fields and sections. |
| FR-18 | The PDF shall show work and education dates as `Mon YYYY`, show `Present` for a current Work Experience entry, and omit an empty education end date. |
| FR-19 | The PDF shall wrap long content across page 2 and later pages without clipping text. |
| FR-20 | The PDF shall contain selectable text, not images of text, and shall use no images or rich-text formatting. |
| FR-21 | The app shall restore a successfully saved resume when the page reloads or the application restarts. |
| FR-22 | The app shall support at most 10 Work Experience entries and at most 10 Education entries. |
| FR-23 | The app shall disable Download PDF or show "Save your resume first" when no resume is saved. |

## Field and Validation Rules

| Area | Rule |
|---|---|
| Personal Info | Name and email are required. Email is valid only when it has a valid email address format. |
| Work Experience | Company, title, and start date are required. An end date is required unless "I currently work here" is checked. |
| Education | Institution, degree, and start date are required. Field of study and end date are optional. |
| Dates | Dates use the `YYYY-MM` browser month-picker format. End dates cannot be before start dates. |
| URLs | LinkedIn and website must start with `http://` or `https://` when supplied. |
| Whitespace | Leading and trailing spaces are trimmed before saving. |
| Character Limits | Name, company, title, institution, degree, field of study, and location: 100; phone: 30; email: 254; LinkedIn/website: 2,048; skills: 1,000; Summary/description: 2,000. |
| Form Limits | Server validation and form `maxlength` shall enforce limits. |
| Error Behavior | Display plain-language field-level errors next to the invalid fields. Save nothing if any rule fails. Error messages shall not repeat submitted values. |

## Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-1 | The app shall run locally on Python 3.11 or newer with FastAPI and `pip` using a one-install-command and one-run-command setup documented in the README. |
| NFR-2 | The app shall listen only on `127.0.0.1`, with no authentication or public-facing deployment setup. |
| NFR-3 | The app shall use the simplest appropriate local persistence mechanism, selected in the architecture stage, with no database server. |
| NFR-4 | Saved resume data shall be stored in a git-ignored local data folder. The data file shall be replaced atomically in one save step so a crash cannot leave a half-written file. |
| NFR-5 | The persistence file path shall be configurable with an environment variable. |
| NFR-6 | A missing persistence file shall result in an empty form. An unreadable file shall produce a generic error. Save shall be refused until the unreadable file is resolved or removed, and the file shall not be overwritten; Clear Resume shall delete it. |
| NFR-7 | No backups, no encryption, no multi-user support. |
| NFR-8 | The app shall support current desktop versions of Chrome and Edge only. |
| NFR-9 | The app shall use no build tooling and no cloud services. |
| NFR-10 | Resume data is PII; it shall not be logged, fixtures shall contain fake data only, and the local data folder shall be excluded from Git. |
| NFR-11 | The UI shall use a simple form and be usable without a full page reload for entry add/remove interactions. |
| NFR-12 | On a standard laptop running locally, form load shall complete in under 1 second. This shall be measured manually in Stage 7, not with automated tests. |
| NFR-13 | On a standard laptop running locally, a Save operation shall complete in under 500 milliseconds. This shall be measured manually in Stage 7, not with automated tests. |
| NFR-14 | On a standard laptop running locally, PDF generation and download for a 1-2 page resume shall complete in under 3 seconds. This shall be measured manually in Stage 7, not with automated tests. |

## Acceptance Criteria

| ID | Given | When | Then |
|---|---|---|---|
| AC-1 | The app is opened with no saved resume | The page loads | An empty form is shown, one empty Work Experience row and one empty Education row are visible, and no saved resume is loaded. |
| AC-2 | Valid resume details are entered | Save is clicked once | A "Saved" message appears, one resume is stored, and the data is shown after reload or application restart. |
| AC-3 | A saved resume exists | Clear Resume is confirmed | The saved resume file is deleted and the form is reset to empty. |
| AC-4 | A Clear Resume confirmation is open | Cancel is clicked | Nothing is deleted and no form or saved state changes. |
| AC-5 | Name or email is empty | Save is clicked | Field-level validation errors appear and nothing is saved. |
| AC-6 | A required Experience or Education field is missing or invalid | Save is clicked | The relevant field-level error appears and no save occurs. |
| AC-7 | An end date is earlier than its start date | Save is clicked | A clear validation error appears and nothing is saved. |
| AC-8 | LinkedIn or website is filled without an allowed URL prefix | Save is clicked | A field-level URL error appears and nothing is saved. |
| AC-9 | Valid text and entry limits are entered | Save is clicked | The server accepts the save and the form is restored with trimmed values. |
| AC-10 | Work or Education entries are shown in the form | Save is clicked | Fully blank rows are omitted, partially filled rows are validated, and the saved resume contains exactly the valid entries shown in the form. |
| AC-11 | A current Work Experience entry is selected | The form is filled and PDF is generated | The end date is disabled and the PDF shows `Present`. |
| AC-12 | A saved resume exists | Download PDF is clicked | `resume.pdf` is downloaded with the fixed layout and all non-empty entered sections. |
| AC-13 | PDF content is long or an entry wraps | The PDF is opened | Text continues on later A4 pages, remains selectable, and is not cut off. |
| AC-14 | Optional fields or sections are empty | PDF is generated | Empty values and empty section headings are omitted. |
| AC-15 | The saved resume file is unreadable | The app loads, Save is attempted, or Clear Resume is confirmed | On load, a generic error is shown and the file is not overwritten; Save is refused with a generic error; on Clear Resume, the unreadable file is deleted and the form is reset. |
| AC-16 | No resume is saved | Download PDF is clicked or inspected | Download PDF is disabled or the app shows "Save your resume first". |
| AC-17 | A saved resume exists and unsaved form edits remain | Download PDF is clicked | The PDF contains the last saved resume and does not include the unsaved edits. |

## Assumptions

- The saved file represents exactly one resume and can be replaced by one Save operation.
- PDF layout can use a server-side PDF library selected during architecture or implementation.
- Browser validation complements but does not replace server-side validation.
- Work and Education entry descriptions use plain text only.
- The name "Clear Resume" is also the delete-resume action.
- PDF output is for basic Latin text and does not need Unicode fallback for non-Latin scripts.
- Characters outside basic Latin are not validated and may not render in the PDF.

## Out of Scope

- Multiple templates or themes
- AI content suggestions or ATS scoring
- LinkedIn or existing-resume import
- User accounts or authentication
- Multi-user support
- Cloud deployment or cloud backup
- DOCX export
- Entry reordering
- Photo upload
- Multiple languages
- Non-Latin scripts
- Right-to-left text
- Sharing or emailing
- Database server
- Corrupt-file recovery UI
- Unsaved-changes warning
- Safari
- Recruiter-facing features
- Letter page format
- Multiple named resumes or drafts
- Encryption or backup management
- Rich text, images, and custom colors

## Open Questions

- None at this stage. PDF library choice and local persistence format are implementation decisions for Stage 2.