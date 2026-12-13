# Resume Builder Verification

**Stage:** 7 - Verification
**Status:** in_review
**Date:** 2026-12-13
**Approved by:** Pending

## Commands and Output Summary

| Command | Result |
|---|---|
| `python -m pytest -q` | Pass: 70 tests passed with 1 existing Starlette deprecation warning. |
| `ruff check .` | Not run: no Ruff configuration or dependency is present in the repository. |
| `python -m uvicorn resume_builder.main:app --app-dir src --host 127.0.0.1 --port 8000` | Pass: app started and remained reachable on `127.0.0.1:8000`. |
| `curl.exe --fail --silent --show-error --output NUL --write-out "HTTP %{http_code}" http://127.0.0.1:8000/` | Pass: HTTP 200 returned. |

## Acceptance Criteria Matrix

| ID | Result | Evidence |
|---|---|---|
| AC-1 | Pass | `test_template_renders_empty_form_and_disables_pdf` verifies one experience row, one education row, and PDF-disabled state for an empty form. |
| AC-2 | Pass | `test_get_root_status_and_saved_resume_state` and `test_delete_clears_saved_resume` verify save, stored resume, API state, and reload-state behavior; storage round-trip tests verify persistence. |
| AC-3 | Pass | `test_delete_clears_saved_resume` verifies confirmed-clear API behavior and no saved resume remains. The OK branch now also collapses both repeatable sections to one empty row. |
| AC-4 | Pass (implementation) | The Cancel branch returns immediately before DELETE or form mutation. OK continues through DELETE, form reset, row collapse, and Download PDF disabling. Browser dialog behavior should be checked manually in Chrome or Edge. |
| AC-5 | Pass | `test_post_rejects_validation_without_exposing_submitted_value` and parameterized validation tests verify missing name/email field errors and no save. Browser inline rendering is manual. |
| AC-6 | Pass | Model and API parameterized tests cover missing and invalid Work Experience and Education fields. Browser inline rendering is manual. |
| AC-7 | Pass | `test_experience_rejects_end_date_before_start_date` and API validation tests verify ordered-date rejection and no save. |
| AC-8 | Pass | Model and API tests verify HTTP/HTTPS URL validation for LinkedIn and website. |
| AC-9 | Pass | `test_resume_trims_values_and_normalizes_empty_optional_fields`, field-limit tests, and storage/API round-trip tests cover trimming and limits. |
| AC-10 | Pass | `test_blank_rows_are_removed_after_trimming` and `test_partially_filled_rows_fail_required_field_validation` verify blank omission and partial-row validation. |
| AC-11 | Pass (implementation) | Ticking “I currently work here” clears and disables the Work Experience end date; unticking re-enables it. `test_current_role_uses_present_and_ignores_empty_sections` verifies the PDF side shows `Present`. |
| AC-12 | Pass | `test_pdf_requires_saved_resume_and_uses_saved_filename` and PDF tests verify saved-only export and `resume.pdf`; fixed layout is covered by PDF tests. |
| AC-13 | Pass | `test_long_content_wraps_to_multiple_a4_pages` verifies later A4 pages and selectable text wrapping. |
| AC-14 | Pass | `test_current_role_uses_present_and_ignores_empty_sections` and PDF special-character tests cover omission of empty optional sections. |
| AC-15 | Pass | Storage and API unreadable-file tests verify generic load/save errors, preserve existing unreadable files, refuse save, and allow Clear Resume deletion. |
| AC-16 | Pass | `test_template_renders_empty_form_and_disables_pdf` verifies `aria-disabled="true"` when no resume is saved. |
| AC-17 | Pass | `test_pdf_contains_last_saved_resume_not_unsaved_fake_name` verifies PDF data comes only from the last saved resume. |

## Manual Verification Items

| Requirement | Target | Result |
|---|---|---|
| AC-4 | Cancel and OK Clear Resume confirmation branches in Chrome or Edge | Implementation passes code inspection; manual browser confirmation pending |
| AC-11 | End-date field clears/disables for a current role and re-enables when unticked | Implementation passes code inspection; manual browser confirmation pending |
| NFR-8 / NFR-12 | Supported desktop browser loads the form in under 1 second | Not yet measured by human |
| NFR-13 | Save completes in under 500 milliseconds | Not yet measured by human |
| NFR-14 | PDF generation and download completes in under 3 seconds for a 1-2 page resume | Not yet measured by human |
| T-08 UI checklist | Add/remove rows, last-row behavior, Clear Resume confirm/cancel, no autosave, inline errors, and no full reload | Not executed |

## Known Issues

- Browser interaction smoke checks and timing measurements remain pending human execution. NFR-12 through NFR-14 are recorded as not yet measured by human.
- The pytest suite reports one FastAPI/Starlette deprecation warning for `TestClient` and `httpx2`; no test failures result.
- Ruff linting is not configured and was not applicable.
