# Resume Builder Code Review

**Stage:** 6 - Code Review
**Status:** in_review
**Date:** 2026-12-13
**Approved by:** Pending

## Summary

The implementation follows the architecture and keeps the FastAPI, Pydantic, JSON-storage, Jinja, and ReportLab components appropriately small. Automated validation and storage coverage is broad, and the suite currently reports 70 passing tests.

## Findings

| ID | Severity | File:line | Issue | Suggested fix | Resolution |
|---|---|---|---|---|---|
| CR-1 | High | `src/resume_builder/static/app.js:289-290` | Clear Resume does not restore the required single-empty-row form state. `form.reset()` restores server-rendered saved values, extra Work Experience and Education rows remain in the DOM, and only their values are cleared. | Collapse each section to one row, clear and rebind that row, reindex it, and re-enable the corresponding Add button. Restore current-role end-date state by running the existing end-date update logic rather than assigning checkbox state directly. | Fixed in the Clear Resume success path: extra repeatable rows are removed, the first row is cleared, and `reindexRows()` restores one row and re-enables both Add buttons. Check in Chrome or Edge: confirm Clear Resume, then confirm one empty Work and one empty Education row remain and both Add buttons are enabled. |
| CR-2 | Medium | `src/resume_builder/static/app.js:70-78`, `src/resume_builder/static/app.js:104-119` | `resetRow()` changes checkbox and input values without invoking the current-role change logic, so an end-date input can remain disabled after removing or clearing a current-role row. | Reset current-role state through the existing `bindCurrentRole` update function or dispatch an equivalent update after clearing the checkbox. | Fixed in `resetRow()`: every cleared end-date input is explicitly re-enabled. Check in Chrome or Edge: select “I currently work here,” confirm the end-date field disables, then remove/reset the row and confirm the end-date field is editable. |
| CR-3 | Low | `src/resume_builder/main.py:56-57` | Whitespace-only required text is normalized to an empty string and may produce Pydantic `string_too_short`, but the handler reports `"Invalid value"` instead of the required-field plain-language message. | The scope authorizes changes only in `app.js`; add a trimmed required-field preflight in the browser and use the existing inline-field error renderer. | Fixed in `app.js`: submit now rejects missing or whitespace-only name, email, and partially filled required entry fields before the API request, showing `"This field is required"` next to or below the relevant field. Check in Chrome or Edge: enter whitespace in Name or Email and click Save; confirm inline required-field messages appear and no save occurs. |
| CR-4 | Low | `src/resume_builder/static/app.js:90-101` | Adding a row clones the first row and calls `resetRow()`, but there is no clone-specific test in the JavaScript test plan. Row behavior is currently manual only. | Add browser automation where the project tooling permits, or retain the explicit Stage 7 manual checklist if no JavaScript test runner is introduced. | No code change was authorized. The existing browser manual checklist remains the verification method. Check in Chrome or Edge: add a row, reset it, remove it, and confirm the remaining row behaves normally without a page reload. |

## Checklist

| Area | Result |
|---|---|
| FR and NFR mapping | Components and tests cover the implemented requirements; T-08 NFR-12 through NFR-14 remain subject to Stage 7 manual verification. |
| Input validation | Pydantic validates required fields, limits, email values, URLs, dates, entry counts, and partial rows. |
| PII and secrets | Tests use fake values; resume values are not logged; `data/` is git-ignored. |
| Error handling | API responses use generic storage/PDF errors and field-level validation responses without submitted PII. |
| PDF | A4 layout, selectable Helvetica text, escaping, fixed section order, optional omission, and wrapping are implemented and tested. |
| Storage | Missing, corrupt, valid, unreadable, atomic-save, cleanup, and delete behavior is covered. |
| Tests | 70 pytest tests pass. JavaScript interactions have a manual checklist rather than automated browser tests. |
| Code quality | Python code is typed and separated by models, storage, routes, and PDF concerns. |
| Dependencies | Dependencies are minimal for the demo and pinned in `requirements.txt`. |

## Verdict

**Fixes applied; Stage 6 remains in review.** CR-1 and CR-2 were corrected in `src/resume_builder/static/app.js`, and CR-3 now uses browser-side trimmed required-field validation within the authorized file scope. CR-4 remains a manual browser-check item. Source changes are limited to `app.js`; server Python and all files outside `src/resume_builder/static/app.js` and this review document were not changed.
