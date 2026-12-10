---
Stage: 3
Status: approved
Date: 2026-12-11
Approved by: Human
---

# Design Review

## Findings

| ID | Severity | Description | Recommendation |
|---|---|---|---|
| DR-1 | High | The architecture does not define field length limits. The 25 MB limit is for the complete persisted file, but it is not an adequate substitute for predictable per-field validation or UI limits. | Add explicit maximum lengths for each string field and the maximum count of repeated Experience and Education entries. Apply the same limits in Pydantic and the web form. |
| DR-2 | High | PII storage location, file permissions, and `.gitignore` behavior are not fully specified. An environment variable can point at a repository path, and existing text says OS permissions alone protect the file. | Define a default local application-data directory outside the source tree, require the configured path not to be inside the repository for local runs, add the PII file/pattern to `.gitignore`, and restrict the JSON file to owner-readable permissions where supported. |
| DR-3 | High | PDF behavior for Unicode and special characters is underspecified. ReportLab can require an embedded Unicode font, and the fixed layout may break with long words or right-to-left text. | Specify and pin a local Unicode-capable font, define printable-text escaping rules, and add PDF tests for punctuation, Unicode names, accented text, long strings, and line wrapping. |
| DR-4 | Medium | The architecture references NFR-1 through NFR-9 as a coverage block, but requirements now contain NFR-10 and NFR-11 and split performance into NFR-4, NFR-5, and NFR-6. This can create traceability gaps in implementation and verification. | Update coverage references to cite all NFRs explicitly and map each performance requirement to a repeatable local timing test. |
| DR-5 | Medium | The design for corrupt persisted JSON is incomplete. It prohibits overwrite but does not define whether the API may still load the form, whether delete can remove the corrupt file, or what user-facing action is available. | Return a clear 500 or data-corruption status without PII, allow `DELETE /api/resume` to remove the corrupt file, and ensure the form can still open with an empty state if an explicit local recovery policy permits that. |
| DR-6 | Medium | The architecture does not fully test the PDF page and size combinations. `clean overflow to additional pages` is not enough to prove that A4 and Letter remain readable or that a 1-2 page sample stays within 3 seconds. | Add A4 and Letter fixtures for short, 1-page, 2-page, long-overflow, and special-character cases, plus timing assertions for generation and download on a standard laptop. |
| DR-7 | Medium | Safe atomic writes need explicit temporary-file and replacement rules. The architecture mentions flush and atomic replacement but omits directory sync, temp cleanup, permissions, and concurrent request handling. | Use a unique temporary file in the storage directory, flush and close it before replace, clean it on failure, restrict permissions, and serialize save/delete operations in the single local process. |
| DR-8 | Low | The architecture has no explicit test seam for storage and PDF generation. Direct use of the filesystem and ReportLab may make failure-path tests nondeterministic. | Define injected storage and PDF-renderer interfaces or application factories so tests can use temporary directories and controlled renderer failures. |

## Agreed Design Decisions

- FastAPI remains the local application framework.
- JSON file storage is sufficient for one demo resume.
- ReportLab is the PDF renderer.
- Jinja with lightweight JavaScript is the frontend approach.
- A4 is the default; Letter is supported.
- The fixed professional resume template remains single-layout.
- No authentication, cloud storage, backup, or database server is added.

## Required Architecture Changes

The following edits are proposed for `docs/architecture.md` and must be approved
before implementation:

1. Update the context's requirement coverage to enumerate FR-1 through FR-14 and
   NFR-1 through NFR-11 accurately.
2. Replace the generic PII/storage text with a concrete local storage location,
   repository exclusion rule, file permission rule, and corrupt-file recovery
   behavior.
3. Add per-field and repeated-entry limits to the data model and validation
   component.
4. Define the Unicode font and PDF edge-case test strategy.
5. Add measurable performance test coverage for form load, save, and PDF
   generation/download.
6. Specify atomic-write cleanup, permission, and save/delete serialization
   behavior.
7. Define test seams for storage and PDF generation.

## Coverage Notes

| Area | Architecture Coverage | Review Result |
|---|---|---|
| Resume form and CRUD | Components, endpoints, data model | Adequate |
| Name/email validation | Pydantic and service | Adequate, subject to length limits |
| Local persistence and deletion | JSON storage and delete flow | Needs recovery and PII-path details |
| A4/Letter selectable-text PDF | ReportLab and export flow | Needs Unicode and edge-case details |
| Performance | NFR references only | Missing test strategy and timing measurement |
| PII | PII notes and log policy | Needs filesystem and repository protections |
| Acceptance unhappy paths | Validation and error handling | Needs corrupt JSON and failure-test details |