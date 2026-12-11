# Resume Builder Architecture

**Stage:** 2 - Architecture (revised in Stage 3)
**Status:** approved
**Date:** 2026-12-11
**Approved by:** Human

## Context

The system is a local, single-user FastAPI demo. It renders one resume form, validates and stores one resume, and generates an A4 PDF on demand. It has no authentication, database server, build tooling, or cloud dependencies.

The architecture serves requirements `FR-1` through `FR-23` and `NFR-1` through `NFR-14`.

## Tech Choices and Rationale

| Area | Recommendation | Alternatives considered | Rationale |
|---|---|---|---|
| Storage | JSON at `./data/resume.json`, with `RESUME_FILE` environment override and atomic temp-file replace via `os.replace` | SQLite | JSON is dependency-free and adequate for one resume. SQLite would add schema and migration complexity without a requirement benefit. |
| PDF | ReportLab using built-in Helvetica | WeasyPrint | ReportLab is lightweight and provides direct page and text controls. Helvetica avoids embedded fonts and supports the basic-Latin scope. |
| UI | One Jinja page plus a small vanilla JavaScript file | Separate static SPA | Jinja keeps the page server-rendered while JavaScript handles entry rows and confirmation dialogs, with no build step. |
| Validation | Pydantic models plus field limits and date rules | Custom request dictionaries | Pydantic provides typed request validation and clear field errors while keeping the implementation small. |

## Component Diagram

```mermaid
flowchart LR
    Browser[Chrome or Edge browser]
    Page[Jinja form page]
    API[FastAPI API]
    Resume[Resume validator]
    Store[JSON file store]
    PDF[ReportLab PDF renderer]

    Browser -->|GET /| Page
    Page -->|GET POST DELETE| API
    Browser -->|GET /api/resume/pdf| API
    API --> Resume
    Resume --> Store
    API --> PDF
    PDF --> Browser
    Store -->|Saved resume| API
```

## Components and Responsibilities

| Component | Responsibility |
|---|---|
| `src/resume_builder/main.py` | FastAPI application setup, static/template routes, and API endpoints |
| Jinja template | Render the resume form and initial saved state |
| Vanilla JavaScript | Add/remove rows, enforce browser limits, submit form actions, and show save/clear feedback |
| Pydantic models | Trim values, enforce lengths, required fields, URLs, date formats, and the 10-entry limit |
| JSON file store | Load, validate readability, atomically replace, and delete `resume.json` |
| ReportLab renderer | Generate the fixed A4 one-column PDF from the last saved resume |

## Source Layout

| Path | Responsibility |
|---|---|
| `src/resume_builder/main.py` | FastAPI application, routes, templates, static files, and validation-error handler |
| `src/resume_builder/models.py` | Pydantic request and resume models, including `EmailStr` |
| `src/resume_builder/storage.py` | JSON load/save/delete and atomic replacement |
| `src/resume_builder/pdf.py` | ReportLab PDF rendering |
| `src/resume_builder/templates/index.html` | One Jinja resume form |
| `src/resume_builder/static/app.js` | Entry add/remove behavior and browser confirmation or feedback |
| `tests/test_models.py` | Pydantic validation and trimming tests |
| `tests/test_storage.py` | JSON load, save, delete, unreadable-file, and atomic-write tests |
| `tests/test_api.py` | Endpoint, status-code, and generic error-response tests |
| `tests/test_pdf.py` | PDF layout, text, escaping, pagination, and filename tests |

## Setup and Run

- Runtime: Python 3.11 or newer.
- `requirements.txt`: `fastapi`, `uvicorn`, `pydantic`, `email-validator`, `jinja2`, `reportlab`, `pytest`, and `httpx`; exact versions are pinned in Stage 5.
- Install: `pip install -r requirements.txt`
- Run: `uvicorn --app-dir src resume_builder.main:app --host 127.0.0.1 --port 8000`
- `pytest.ini`: set `pythonpath = src`
- Storage override: set `RESUME_FILE` to a file path; the default is `./data/resume.json`.

## Data Model

```text
Resume
  personalInfo:
    name, email, phone, location, linkedin, website
  summary
  skills
  experience[]:
    company, title, startDate, endDate, current, description
  education[]:
    institution, degree, fieldOfStudy, startDate, endDate
```

The JSON file stores the same data structure. Fully blank Work Experience and Education rows are omitted; partially filled rows remain and are validated as entries.

The page-load state carries `saved` and `unreadable` flags to Jinja. These flags control the generic error banner and Download PDF availability. Save and Clear update both flags locally without a page reload.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Render the form and restore the saved resume, or an empty form if the file is missing |
| `GET` | `/api/resume` | Return the last saved resume for client initialization |
| `POST` | `/api/resume` | Validate and atomically replace the saved resume |
| `DELETE` | `/api/resume` | Delete the saved resume file, including an unreadable file, and return an empty form state |
| `GET` | `/api/resume/pdf` | Generate and download `resume.pdf` from the last saved resume |

## Status Codes

| Request | Success | Expected errors |
|---|---|---|
| `GET /` | `200` for missing, readable, and unreadable files | Render an empty form plus generic error for unreadable files |
| `GET /api/resume` | `200` with saved resume, or `200` with an empty resume for a missing file | `500` with a generic unreadable-file error |
| `POST /api/resume` | `200` with `"Saved"` | `422` for validation or malformed JSON; `409` for an unreadable file; `500` for an atomic write failure |
| `DELETE /api/resume` | `204` | `500` for a delete failure |
| `GET /api/resume/pdf` | `200` with `resume.pdf` | `404` with `"Save your resume first"` when no saved resume exists; `409` for an unreadable file; `500` for a render failure |

FastAPI's default `422` response is replaced by a small handler that returns `{"errors":[{"field":"...","message":"..."}]}` for Pydantic validation and malformed JSON. Field paths and fixed generic messages contain no submitted values or PII.

## Data Flows

### Save

1. The browser sends the form data to `POST /api/resume`.
2. `models.py` removes fully blank rows, where every text field is empty after trimming and `current=false`; a ticked current-role box alone is partial and invalid.
3. Pydantic trims remaining text, validates `EmailStr` email values, entry rules, URLs, `YYYY-MM` dates with months `01`-`12`, limits, and entry counts.
4. A current Work Experience entry stores `endDate=null` and ignores any posted end value. Otherwise its end date is required and cannot precede start date. Education end date is optional.
5. On success, the store creates `data/` if missing, writes to a uniquely named temporary file in the same directory, and calls `os.replace`.
6. After write failure or cancellation, the temporary file is removed. The existing saved file remains unchanged.
7. The API returns `"Saved"`; no partial-save state is retained.

### Clear

1. The browser requires confirmation.
2. `DELETE /api/resume` deletes the configured resume file.
3. The form resets to empty. If no file exists, the operation remains a successful empty reset.

### PDF Export

1. The browser calls `GET /api/resume/pdf`.
2. The server reads only the last successfully saved resume; unsaved form edits are not included.
3. ReportLab XML-escapes text and converts Summary and description newline characters to `<br/>`, then creates an A4 portrait PDF with 20 mm margins, Helvetica text, fixed section order, thin heading rules, and page wrapping.
4. The response uses `Content-Disposition: attachment; filename="resume.pdf"` and is returned as the `resume.pdf` download.

Jinja autoescape remains enabled. Saved data is embedded with `|tojson` in a `<script type="application/json">` block and is never string-concatenated into JavaScript.

## Data Flow Diagrams

### Level 0: Context

```mermaid
flowchart LR
    User(["Job seeker"])
    System["Resume Builder app"]
    Disk[("data/resume.json")]
    User -->|"form data, clear and download requests"| System
    System -->|"form page, messages, resume.pdf"| User
    System <-->|"read, replace, delete"| Disk
```

### Level 1: Processes and data store

```mermaid
flowchart TB
    U(["User in Chrome or Edge"])
    P1["1 Serve form page"]
    P2["2 Validate resume"]
    P3["3 Save resume"]
    P4["4 Clear resume"]
    P5["5 Render PDF"]
    D1[("D1 resume.json")]

    U -->|"GET /"| P1
    P1 -->|"read"| D1
    D1 -->|"saved resume, or empty, or unreadable"| P1
    P1 -->|"HTML form, saved values, error banner"| U

    U -->|"POST /api/resume, form JSON"| P2
    P2 -->|"422 field errors"| U
    P2 -->|"valid trimmed resume"| P3
    P3 -->|"temp file, then os.replace"| D1
    P3 -->|"200 Saved, 409 or 500"| U

    U -->|"DELETE /api/resume"| P4
    P4 -->|"delete file"| D1
    P4 -->|"204"| U

    U -->|"GET /api/resume/pdf"| P5
    D1 -->|"last saved resume"| P5
    P5 -->|"resume.pdf, or 404, 409, 500"| U
```

### Save flow

```mermaid
sequenceDiagram
    actor User
    participant JS as app.js
    participant API as main.py
    participant M as models.py
    participant S as storage.py
    participant F as resume.json

    User->>JS: Click Save
    JS->>API: POST /api/resume with form JSON
    API->>S: check saved file state
    S->>F: read
    alt file unreadable
        API-->>JS: 409 generic error, nothing written
    else file missing or readable
        API->>M: drop blank rows, trim, validate
        alt invalid
            M-->>API: field paths and messages
            API-->>JS: 422 without submitted values
        else valid
            API->>S: save resume
            S->>F: write temp file, then os.replace
            alt write fails
                API-->>JS: 500 generic, old file unchanged
            else success
                API-->>JS: 200 Saved
            end
        end
    end
    JS-->>User: Saved message or field errors
```

### Page load flow

```mermaid
sequenceDiagram
    actor User
    participant API as main.py
    participant S as storage.py
    participant F as resume.json

    User->>API: GET /
    API->>S: load
    S->>F: read
    alt file missing
        API-->>User: empty form, Download PDF disabled
    else file readable
        API-->>User: form filled with saved resume
    else file unreadable
        API-->>User: empty form, generic error, Save refused
    end
```

### Clear Resume flow

```mermaid
sequenceDiagram
    actor User
    participant JS as app.js
    participant API as main.py
    participant S as storage.py
    participant F as resume.json

    User->>JS: Click Clear Resume
    JS->>User: Browser confirm dialog
    alt Cancel
        JS-->>User: nothing changes
    else Confirm
        JS->>API: DELETE /api/resume
        API->>S: delete
        S->>F: remove file if it exists, including unreadable
        API-->>JS: 204
        JS-->>User: form reset to empty
    end
```

### PDF export flow

```mermaid
sequenceDiagram
    actor User
    participant API as main.py
    participant S as storage.py
    participant P as pdf.py
    participant F as resume.json

    User->>API: GET /api/resume/pdf
    API->>S: load last saved resume
    S->>F: read
    alt nothing saved
        API-->>User: 404 Save your resume first
    else file unreadable
        API-->>User: 409 generic error
    else readable
        API->>P: render A4 PDF
        P->>P: escape and wrap text, omit empty sections
        alt render fails
            API-->>User: 500 generic error
        else success
            API-->>User: 200 resume.pdf attachment
        end
    end
    Note over User,API: Unsaved form edits are never included
```

## Error Handling

| Situation | Behavior |
|---|---|
| Missing resume file | Return an empty resume; show no saved state |
| Invalid Save payload | Return field-level plain-language validation errors; do not write the file |
| Unreadable resume file | An existing file is unreadable if its JSON is invalid or it fails resume-model validation. Show an empty form plus a generic error; refuse Save until Clear Resume deletes the unreadable file |
| Clear Resume | Delete the unreadable file if it exists; reset the form |
| PDF generation failure | Return a generic server error without exposing resume content |
| Atomic write failure | Return a generic Save error and leave the existing saved file unchanged |

No resume values or PII are included in logs or error messages.

## Security and PII Notes

- Bind FastAPI only to `127.0.0.1`.
- No authentication is needed because the app is a local demo.
- The resume contains PII and is stored only in the git-ignored `data/` directory or configured file path.
- No PII is logged. Test fixtures use fake data.
- There is no encryption, backup, multi-user access, or cloud synchronization.

## Risks

| Risk | Mitigation |
|---|---|
| JSON corruption or unreadable content | Read errors produce a generic error; Save refuses overwrite; Clear Resume removes the file |
| Crash during Save | Write to a same-directory temporary file and atomically replace the target |
| PDF text overflow | ReportLab paragraph and frame wrapping across A4 pages |
| Helvetica rendering outside basic Latin | Basic-Latin-only scope; no embedded Unicode font support |
| Single-user file assumptions | No locking or concurrency support is implemented; demo scale remains local and single-user |

## Test Plan

| Test file | Coverage |
|---|---|
| `test_models.py` | Required fields, trimming, `EmailStr`, URLs, `YYYY-MM` dates, end-date rules, length limits, blank-row handling, and 10-entry limits |
| `test_storage.py` | Missing, valid, unreadable, atomic save, delete, and `RESUME_FILE` behavior using fake PII |
| `test_api.py` | GET/POST/DELETE/PDF status codes, field-path error shape, no submitted values in errors, and saved-versus-unsaved PDF behavior |
| `test_pdf.py` | A4 portrait layout, Helvetica text, escaping, optional-section omission, `Present`, line breaks, and page wrapping |

`NFR-12` form-load, `NFR-13` Save, and `NFR-14` PDF generation/download times are measured manually in Stage 7 on a standard laptop, not by automated tests.
