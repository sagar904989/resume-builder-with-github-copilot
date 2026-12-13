# Resume Builder Pull Request Description

**Stage:** 8 - PR
**Status:** in_review
**Date:** 2026-12-13
**Approved by:** Pending

## Title

Add local resume builder with atomic storage and PDF export

## Summary

This pull request delivers the Resume Builder as a local single-user FastAPI application. It provides a resume form, inline validation, atomic JSON persistence, browser interactions, and A4 PDF export with a fixed ATS-friendly layout.

## Changes

- Added Pydantic resume models with required fields, character limits, URL and date validation, blank-row handling, and 10-entry limits.
- Added atomic JSON storage with unreadable-file protection, environment path override, and resumable file deletion.
- Added FastAPI routes for form rendering, save, clear, saved resume retrieval, and PDF download.
- Added a Jinja form template and vanilla JavaScript for repeatable entries, required-field feedback, Clear Resume confirmation, and current-role end-date behavior.
- Added ReportLab PDF rendering with A4 geometry, selectable text, fixed section order, optional-section omission, line breaks, and pagination.
- Added pinned dependencies and local setup instructions.
- Added pytest coverage for models, storage, API behavior, templates, and PDF output.

## Linked requirements

- **Functional:** FR-1 through FR-23
- **Non-functional:** NFR-1 through NFR-14
- **Acceptance criteria:** AC-1 through AC-17
- **Implementation tasks:** T-01 through T-09
- **Architecture:** JSON storage, FastAPI, Jinja, vanilla JavaScript, Pydantic, and ReportLab

## How it was tested

| Check | Result |
|---|---|
| `python -m pytest -q` | 70 tests passed; one existing FastAPI/Starlette deprecation warning remains. |
| JavaScript syntax | `node --check src/resume_builder/static/app.js` passed. |
| Local server | `python -m uvicorn resume_builder.main:app --app-dir src --host 127.0.0.1 --port 8000` started successfully. |
| HTTP smoke check | `http://127.0.0.1:8000/` returned HTTP 200. |
| Ruff | Not applicable; no Ruff configuration or dependency is present. |
| Acceptance criteria | Automated evidence covers AC-1 through AC-17. AC-4 and AC-11 have implementation-pass evidence and require final manual browser confirmation. |

Human verification remains pending:

- NFR-12: form load under 1 second
- NFR-13: Save under 500 milliseconds
- NFR-14: PDF generation and download under 3 seconds for a 1-2 page resume
- T-08 browser interaction checklist in supported desktop Chrome or Edge

## Risks and rollback

**Risks**

- Human Chrome/Edge interaction and performance measurements are not yet recorded.
- The app is explicitly single-user and does not implement file locking or concurrent-write protection.
- PDF support is limited to the documented basic-Latin scope.
- Resume data is PII and is stored locally in the git-ignored `data/` directory or a configured path.

**Rollback**

1. Close or stop the local Uvicorn process.
2. Revert this pull request.
3. Restore the previous application or remove generated `data/resume.json` if the revert is not intended to preserve local resume data.

## Reviewer checklist

- [ ] Personal Info, summary, skills, experience, and education fields render correctly.
- [ ] Required fields and limits produce field-level errors and prevent save.
- [ ] Add/remove controls preserve one empty row and support the 10-entry limit.
- [ ] Canceling Clear Resume changes nothing; confirming it deletes and resets.
- [ ] Current-role selection clears and disables End date; unticking re-enables it.
- [ ] Saved resume survives reload and restart.
- [ ] Download PDF uses only the last saved resume.
- [ ] PDF is A4 portrait, selectable, correctly ordered, and wraps across pages.
- [ ] Unreadable files are generic, preserve data, and can be cleared.
- [ ] No resume PII appears in logs or error responses.
- [ ] Human measurements for NFR-12, NFR-13, and NFR-14 are recorded.

## Suggested branch name

`feature/resume-builder`

## Conventional commit title

`feat: add local resume builder with PDF export`
