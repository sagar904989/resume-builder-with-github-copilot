---
applyTo: "src/**"
---
- Python 3.11+, FastAPI, Pydantic models for all request and response bodies.

- Use type hints and keep functions small. Separate routes, services and storage.

- Validate input. Return clear HTTP errors (422 or 404) and never expose stack traces.

- Never log resume content. It is PII.

- No hard-coded paths or secrets. Read config from environment variables.