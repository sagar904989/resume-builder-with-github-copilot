# Resume Builder Implementation Plan

**Stage:** 4 - Implementation Plan
**Status:** approved
**Date:** 2026-12-11
**Approved by:** Human

## Tasks

| ID | Title | Depends on | Files | Test | Covers | Status |
|---|---|---|---|---|---|---|
| T-01 | Repairing and re-enabling the implementation gate | — | `.github/hooks/hitl-gate.json`, `scripts/gate-check.sh` | Gate covers Stages 1-4 only. `scripts/gate-check.sh` reads an alternate state file through `SDLC_STATE`; the human runs the Git Bash test and confirms the denied (Stage 4 not approved) and allowed (Stages 1-4 approved) cases before T-02 starts. No `src/` or `tests/` files are created before T-01 is done. | — | done |
| T-02 | Setting up the Python project | T-01 | `requirements.txt` (FastAPI, Uvicorn, Pydantic, email-validator, Jinja2, ReportLab, pytest, httpx with versions pinned from the packages actually installed), `pytest.ini` (`pythonpath = src`), `src/resume_builder/__init__.py` | Check Python is 3.11 or newer; install requirements; run pytest import smoke check through the `src` layout. Pin resolved installed versions, not guessed versions. | NFR-1, NFR-9 | done |
| T-03 | Validating resume models | T-02 | `src/resume_builder/models.py`, `tests/test_models.py` | Test required fields, limits, trimming, EmailStr, URLs, `YYYY-MM` date syntax and months `01`-`12`, end-date ordering, current-role normalization, blank/partial rows, and entry caps. Use fake resume values only. | FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-9, FR-22, AC-5, AC-6, AC-7, AC-8, AC-9, AC-10, NFR-10 | done |
| T-04 | Persisting the resume atomically | T-02, T-03 | `src/resume_builder/storage.py`, `tests/test_storage.py`, `.gitignore` | Test missing/readable/unreadable JSON and model-invalid files, environment override, data directory creation, `.gitignore` exclusion of `data/`, uniquely named same-directory temporary file, atomic replacement, failure cleanup, old-file preservation, deletion, and absence of backup/encryption sidecars. Use fake resume values only. | FR-10, FR-13, FR-21, AC-2, AC-3, AC-9, AC-15, NFR-3, NFR-4, NFR-5, NFR-6, NFR-7, NFR-10 | done |
| T-05 | Rendering the resume PDF | T-02, T-03 | `src/resume_builder/pdf.py`, `tests/test_pdf.py` | Test A4 geometry, selectable text, fixed section order, XML escaping and newlines, optional content omission, date formatting and Present, filename, and multi-page wrapping. | FR-14, FR-15, FR-16, FR-17, FR-18, FR-19, FR-20, AC-11, AC-13, AC-14 | done |
| T-06 | Implementing FastAPI routes and validation errors | T-03, T-04, T-05 | `src/resume_builder/main.py`, `src/resume_builder/templates/index.html` (minimal placeholder), `src/resume_builder/static/.gitkeep`, `tests/test_api.py` | Test GET `/` status code and saved/unreadable flags passed to the template. Also test POST/DELETE/PDF behavior and status codes, malformed JSON and validation 422 shape, unreadable-file states, no PII in errors or captured logs, saved-only PDF, and atomic-save failure response. | FR-9, FR-10, FR-11, FR-12, FR-13, FR-14, FR-21, FR-23, AC-2, AC-3, AC-5, AC-6, AC-7, AC-8, AC-9, AC-12, AC-15, AC-17, NFR-6, NFR-10 | done |
| T-07 | Rendering the resume form template | T-06 | `src/resume_builder/templates/index.html`, `tests/test_api.py` | Replace the placeholder with the complete template and automate page-content tests: saved/unreadable flags; Download PDF disabled when nothing is saved or the file is unreadable; `maxlength` attributes; saved data embedded using `|tojson` in `<script type="application/json">`; `</script>` in a resume value cannot break the page; Jinja autoescape remains enabled. | FR-1, FR-2, FR-3, FR-4, FR-5, FR-6, FR-7, FR-8, FR-23, AC-1, AC-16, NFR-10 | done |
| T-08 | Implementing form interactions | T-07 | `src/resume_builder/static/app.js` | Human-run manual checklist in supported desktop Chrome or Edge: add/remove rows and last-row behavior; Clear Resume confirm/cancel; no autosave; field errors appear next to fields; interactions do not require a full page reload. | FR-4, FR-6, FR-8, FR-11, FR-12, FR-13, AC-4, AC-10, AC-11, NFR-8, NFR-11 | done |
| T-09 | Documenting local setup and run | T-06, T-08 | `README.md` | Run documented install and run commands in a clean Python 3.11+ environment; verify the app answers at `127.0.0.1:8000` and the run command specifies `--host 127.0.0.1`. | NFR-1, NFR-2, NFR-9 | in_review |

## Stage 7 Manual Verification

`NFR-12` through `NFR-14` are **Stage 7, manual, not part of the Stage 5 loop**. Record results in `docs/verification.md` on a standard laptop:

| Requirement | Manual target |
|---|---|
| NFR-12 | Form load under 1 second |
| NFR-13 | Save under 500 milliseconds |
| NFR-14 | PDF generation and download under 3 seconds for a 1-2 page resume |

Stage 7 also includes a manual UI checklist for adding/removing entries, confirming/cancelling Clear Resume, and verifying Download PDF is disabled (or prompts "Save your resume first") when no resume is saved.

## Scope Notes

- T-01 must be completed before creating any file under `src/` or `tests/`.
- No file locking, schema versions, Letter page size, Unicode fonts, or corrupt-file recovery UI are included.