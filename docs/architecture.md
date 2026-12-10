---
Stage: 2
Status: approved
Date: 2026-12-10
Approved by: Human
---

# Architecture

## Context

The Resume Builder is a standalone, local FastAPI demo for one user. It provides
a form for resume data, persists one complete resume, and exports selectable-text
PDF documents using a fixed professional template.

The architecture directly implements:

- FR-1 through FR-14: resume editing, persistence, deletion, and PDF export
- NFR-1 through NFR-9: local Python/FastAPI operation, setup, browser support,
  performance, PII handling, and demo-scale limits
- AC-1 through AC-7: reload persistence, validation, deletion, PDF download,
  selectable text, and page overflow

## Tech Choices and Rationale

| Choice | Option A | Option B | Recommendation |
|---|---|---|---|
| Storage | A JSON file under local application data | SQLite database | JSON file |
| PDF library | ReportLab | WeasyPrint | ReportLab |
| Frontend | Jinja server-rendered templates with lightweight JavaScript | Separate JavaScript SPA | Jinja with lightweight JavaScript |

### Storage

**Recommended: JSON file.** The app stores one resume, has no authentication,
and is limited to one local user. A JSON file is transparent, easy to delete,
and sufficient for the 25 MB application-data limit. A local SQLite database
would add migration and locking complexity without providing meaningful benefit
for this data shape.

### PDF

**Recommended: ReportLab.** It produces selectable text, supports explicit A4
and Letter layouts, and gives direct control over overflow and page breaks.
WeasyPrint can also produce text PDFs but adds browser-engine dependencies and
is a less minimal fit for the required one-command local demo.

### Frontend

**Recommended: Jinja server-rendered templates with lightweight JavaScript.**
FastAPI can serve the form and static assets directly, avoiding a separate build
tool and development server. JavaScript is limited to dynamic experience,
education, save, delete, and download interactions.

**Human choice requested:** The architecture recommends JSON + ReportLab +
Jinja, but the storage, PDF-library, and frontend choices remain explicit
approval decisions.

## Component Diagram

```mermaid
flowchart LR
    User[Local browser] --> UI[Templates and static assets]
    UI --> Routes[FastAPI routes]
    Routes --> ResumeService[Resume service]
    ResumeService --> Validator[Pydantic validation]
    ResumeService --> Storage[Local JSON storage]
    ResumeService --> PDF[ReportLab PDF renderer]
    PDF --> Download[Selectable-text PDF response]
```

## Components

| Component | Responsibility |
|---|---|
| FastAPI application | Application setup, route registration, static/template configuration, and configuration loading |
| Route layer | HTTP parsing and responses for form, resume CRUD, and PDF download |
| Pydantic models | Define and validate personal information, summary, experience, education, skills, and page size |
| Resume service | Coordinate validation, load/save/delete operations, size checks, and PDF export |
| Local JSON storage | Read, atomically replace, or delete the single resume file |
| PDF renderer | Render the fixed layout with selectable text and A4/Letter page handling |
| Web UI | Render the form, manage repeatable entries, call API endpoints, and show clear validation errors |

## Data Model

```mermaid
erDiagram
    RESUME {
        string name
        string email
        string phone
        string location
        string linkedin
        string website
        string summary
        string skills
    }
    WORK_EXPERIENCE {
        string company
        string title
        string start_date
        string end_date
        string description
    }
    EDUCATION {
        string institution
        string degree
        string field_of_study
        string start_date
        string end_date
    }
    RESUME ||--o{ WORK_EXPERIENCE : contains
    RESUME ||--o{ EDUCATION : contains
```

- `Resume` is the only persisted aggregate.
- `experience` and `education` are ordered lists.
- `end_date` may contain a UI-level `Present` value.
- Name and email are required; email and optional LinkedIn/website values use
  format validation.
- Persisted application data is subject to the 25 MB limit.

## API Endpoints

| Method | Path | Purpose | Success | Key errors |
|---|---|---|---|---|
| GET | `/` | Render the resume form | 200 HTML | 500 for unavailable application data |
| GET | `/api/resume` | Load the saved resume, or an empty resume if none exists | 200 JSON | 500 storage failure |
| POST | `/api/resume` | Create or replace the single saved resume | 200 JSON | 422 validation; 413 size limit; 500 storage failure |
| DELETE | `/api/resume` | Delete persisted resume data | 204 | 500 storage failure |
| GET | `/api/resume/pdf?page_size=A4` | Generate and download the saved resume PDF | 200 PDF | 404 no saved resume; 422 invalid page size; 500 generation failure |

## Data Flow

### Save

1. The browser submits resume JSON.
2. FastAPI deserializes the body into Pydantic models.
3. Pydantic and the resume service validate required fields and formats.
4. The service serializes the complete resume and checks the 25 MB limit.
5. Storage writes to a temporary file in the same directory, flushes it, and
   atomically replaces the existing resume file.
6. The API returns the saved model; the UI replaces repeated-entry state with
   the server result.

### Export PDF

1. The browser requests PDF download with A4 or Letter.
2. The service loads the saved resume; an absent record produces 404.
3. The renderer creates a fixed-layout, selectable-text PDF.
4. FastAPI returns the PDF bytes with a download filename and PDF content type.
5. The renderer lets overflow continue onto later pages without truncation.

### Delete

1. The UI confirms deletion and calls `DELETE /api/resume`.
2. Storage removes the persisted JSON file.
3. The UI resets its in-memory form to an empty resume.

## Error Handling

- Validation failures return HTTP 422 with field-specific, user-readable messages.
- Missing saved resume data returns HTTP 404 for PDF export.
- Unsupported page sizes return HTTP 422.
- Storage I/O, JSON corruption, and PDF generation failures return HTTP 500
  without stack traces or resume content.
- Atomic save replacement prevents partially written resume files.
- Invalid persisted JSON is handled as a storage error; the app must not expose
  or overwrite PII automatically.

## PII and Security Notes

- Resume content is PII and must never be written to application logs.
- Test fixtures use only obviously fake values such as `Test User` and
  `test@example.com`.
- Storage location is configured by environment variable, with no real-user
  default path hard-coded in source.
- Persisted JSON is local application data; operating-system file permissions
  are responsible for local access control.
- The app requires no authentication or network database and is intended only
  for local use.
- Delete removes the complete persisted resume; it does not create backups.
- The browser and server must use HTML escaping for fields and PDF text escaping
  where required by the rendering library.

## Risks

| ID | Risk | Mitigation |
|---|---|---|
| R-1 | Interrupted or corrupted JSON writes | Atomic temporary-file replacement and parse validation |
| R-2 | Resume exceeds the 25 MB application-data limit | Check serialized size before save and return a clear 413 response |
| R-3 | PDF layout overflows or splits awkwardly | ReportLab page sections and explicit overflow tests for A4 and Letter |
| R-4 | Optional fields contain malformed URLs or email values | Pydantic format validation and clear 422 field errors |
| R-5 | PII appears in logs or test fixtures | Centralized non-content logging and fake-only fixture policy |
| R-6 | Long text breaks PDF layout | Fixed professional template with wrapping and clean page overflow |
| R-7 | Browser support differences affect repeatable fields | Progressively enhanced HTML and standard DOM APIs |

## Assumptions

- The user runs the app on one local machine and opens it in Chrome, Edge, or Safari.
- The single JSON file is acceptable at demo scale.
- ReportLab supports the fixed layout and selectable-text requirement.
- Environment variables provide the storage location and application settings.
- No backup or cloud synchronization is required.