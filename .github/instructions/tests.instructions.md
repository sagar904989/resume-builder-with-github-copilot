---
applyTo: "tests/**"
---
- Use pytest and FastAPI `TestClient`.
- Use obviously fake data only (e.g. "Test User", "test@example.com").
- Write one test per acceptance criterion, plus unhappy paths.
- Use a temp directory for storage. Never write to the real data folder.
- Names follow `test_<behaviour>_<condition>`.