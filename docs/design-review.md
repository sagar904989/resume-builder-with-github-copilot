# Resume Builder Design Review

**Stage:** 3 - Design Review
**Status:** approved
**Date:** 2026-12-11
**Approved by:** Human

## Summary

The architecture is simple and appropriate for the demo. The recommended JSON store, ReportLab, Jinja, and Pydantic choices fit the requirements and avoid unnecessary infrastructure. The review identified 10 findings covering unreadable-file behavior, validation and status shapes, date handling, row semantics, PDF rendering, PII-safe templates, and temporary-file cleanup.

## Findings

| ID | Severity | Description | Recommendation |
|---|---|---|---|
| DR-1 | High | `GET /` is not assigned a specific HTTP response in the status-code table. Its unreadable-file behavior must be an empty form plus generic error while Save remains refused, or it can conflict with NFR-6 and AC-15. | Define `GET /` as `200` for missing, readable, and unreadable files; unreadable files render an empty form plus a generic error and do not expose file details. |
| DR-2 | Medium | The architecture says blank rows are removed in `models.py`, but does not state how a partial blank row is distinguished or whether trimming occurs before required-field checks. | Define the model pre-validation step as: remove rows whose all entry fields are blank after trimming, then trim remaining values and run Pydantic required-field/date/limit validation. |
| DR-3 | Medium | PDF rendering says to escape XML characters and preserve line breaks, but it does not specify newline conversion for ReportLab `Paragraph`. | Convert newline characters in summary and experience descriptions to `<br/>` after XML escaping so PDF output preserves line breaks. |
| DR-4 | Medium | An atomic-write failure should leave the old file unchanged, but the architecture does not say how to create `data/`, name temporary files, or clean them up. | Create `data/` if missing. Use a uniquely named temporary file in the same folder and remove it after any failure. |
| DR-5 | Low | Requirement traceability is not assigned to the implementation plan. | Do not add a traceability matrix to `architecture.md`; put a `Covers` column in the Stage 4 implementation plan containing FR, NFR, and AC IDs. |
| DR-6 | High | The architecture does not fix the 422 response shape or malformed JSON behavior. | Use `{"errors":[{"field":"experience.0.company","message":"..."}]}` for validation and malformed JSON. Messages are fixed and generic, never submitted values. |
| DR-7 | High | "Unreadable" is not formally defined and the template state is not specified. | Define unreadable as a file that exists but contains invalid JSON or fails resume-model validation. Pass saved and unreadable flags to Jinja; the template controls the generic error banner and Download PDF disabling. Save and Clear update those flags without a reload. |
| DR-8 | Medium | Date validation is incomplete for month range and current-role end-date normalization. | Validate `YYYY-MM` with month `01` through `12`. If current is true, store `endDate` as `null` and ignore any posted value; otherwise end date is required and cannot precede start date. Education end date remains optional. |
| DR-9 | Medium | Blank-row detection is ambiguous for a current-role checkbox or whitespace-only text. | A row is blank only when all text fields are empty after trimming and `current` is false. A ticked current-role box alone is partial and fails required-field validation. |
| DR-10 | Medium | The architecture does not state Jinja escaping rules for saved values. | Keep Jinja autoescape enabled. Embed saved data with `|tojson` in a `<script type="application/json">` block; never concatenate saved values into JavaScript strings. |

## Agreed Design Decisions

- One JSON file, atomic replace, and no database server are sufficient for demo scale.
- ReportLab with built-in Helvetica is the selected PDF implementation.
- Jinja plus vanilla JavaScript avoids build tooling.
- Pydantic and a small validation-error handler provide server-side validation and generic field errors.
- Unreadable files block Save until Clear Resume removes the file.
- PDF export reads only the last saved resume.
- `NFR-12` through `NFR-14` are manual Stage 7 checks, not automated tests.

## Required Architecture Changes

| ID | Change |
|---|---|
| ARC-1 | Add `GET /` to the status-code table: `200` for missing, readable, and unreadable files; unreadable files produce an empty form and generic error. |
| ARC-2 | Clarify model processing order: blank-row detection and removal, trim remaining fields, then Pydantic validation. |
| ARC-3 | Clarify PDF description rendering: XML-escape text, then convert description newlines to `<br/>` before ReportLab `Paragraph` rendering. |
| ARC-4 | Create `data/` if missing. Use a uniquely named temporary file in the same directory and remove it after save failure or cancellation. |
| ARC-5 | Keep the architecture without a requirement traceability matrix; the Stage 4 implementation plan shall include a `Covers` column for FR, NFR, and AC IDs. |
| ARC-6 | Specify the fixed `422` JSON shape for Pydantic validation and malformed JSON: `{"errors":[{"field":"...","message":"..."}]}`, with no submitted values. |
| ARC-7 | Define unreadable JSON and model failures. Pass `saved` and `unreadable` flags to Jinja; control the error banner and Download PDF state from those flags. Update them after Save and Clear without a reload. |
| ARC-8 | Specify `YYYY-MM` month `01`-`12` validation, current-role `endDate` normalization to `null`, ignored posted end values, required education/work end rules, and optional education end date. |
| ARC-9 | Define blank rows as all text fields empty after trimming with `current=false`; a ticked current-role box alone is partial and invalid. |
| ARC-10 | Require Jinja autoescape and `|tojson` in an `application/json` script block; prohibit JavaScript string concatenation of saved values. |

## Approval Impact

On approval of this review, apply all `ARC-1` through `ARC-10` items to `docs/architecture.md`. The architecture shall then be re-reviewed as the revised Stage 2 document before Stage 4 begins. Update its header to identify the revision:

`**Stage:** 2 - Architecture (revised in Stage 3)`