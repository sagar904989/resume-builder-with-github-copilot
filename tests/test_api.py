from pathlib import Path

import pytest
import logging
from fastapi.testclient import TestClient

from resume_builder import main
from resume_builder.main import app
from resume_builder import storage
from resume_builder.storage import ResumeStorageError


@pytest.fixture
def client(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> TestClient:
    monkeypatch.setenv("RESUME_FILE", str(tmp_path / "resume.json"))
    return TestClient(app)


def valid_resume() -> dict:
    return {
        "personalInfo": {"name": "Test User", "email": "test@example.com"},
        "summary": "Test summary",
        "experience": [],
        "education": [],
    }


def test_get_root_status_and_saved_resume_state(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Resume Builder" in response.text

    save_response = client.post("/api/resume", json=valid_resume())
    assert save_response.status_code == 200

    api_response = client.get("/api/resume")
    assert api_response.status_code == 200
    assert api_response.json()["saved"] is True


def test_post_rejects_validation_without_exposing_submitted_value(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/resume",
        json={"personalInfo": {"name": "PII Test Value"}},
    )

    assert response.status_code == 422
    body = response.json()
    assert "PII Test Value" not in str(body)
    assert set(body) == {"errors"}
    assert all(set(error) == {"field", "message"} for error in body["errors"])


def test_post_rejects_malformed_json(client: TestClient) -> None:
    response = client.post(
        "/api/resume",
        content="{bad json",
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    assert "errors" in response.json()


def test_delete_clears_saved_resume(client: TestClient) -> None:
    client.post("/api/resume", json=valid_resume())

    response = client.delete("/api/resume")

    assert response.status_code == 204
    assert client.get("/api/resume").json() == {"saved": False, "resume": None}


def test_pdf_requires_saved_resume_and_uses_saved_filename(
    client: TestClient,
) -> None:
    missing = client.get("/api/resume/pdf")
    assert missing.status_code == 404
    assert missing.json()["detail"] == "Save your resume first"

    client.post("/api/resume", json=valid_resume())
    response = client.get("/api/resume/pdf")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/pdf")
    assert response.headers["content-disposition"] == (
        'attachment; filename="resume.pdf"'
    )


def test_unreadable_file_is_generic_and_save_is_refused(
    client: TestClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    resume_path = tmp_path / "resume.json"
    resume_path.write_text("{invalid", encoding="utf-8")
    monkeypatch.setenv("RESUME_FILE", str(resume_path))

    root = client.get("/")
    api = client.get("/api/resume")
    save = client.post("/api/resume", json=valid_resume())

    assert root.status_code == 200
    assert "could not be read" in root.text
    assert api.status_code == 500
    assert save.status_code == 409


@pytest.mark.parametrize(
    ("resume_payload", "field", "message"),
    [
        (
            {"personalInfo": {"email": "test@example.com"}, "experience": [], "education": []},
            "personalInfo.name",
            "This field is required",
        ),
        (
            {
                "personalInfo": {"name": "N" * 101, "email": "test@example.com"},
                "experience": [],
                "education": [],
            },
            "personalInfo.name",
            "Too long",
        ),
        (
            {
                "personalInfo": {"name": "Test User", "email": "not-an-email"},
                "experience": [],
                "education": [],
            },
            "personalInfo.email",
            "Enter a valid email address",
        ),
        (
            {
                "personalInfo": {
                    "name": "Test User",
                    "email": "test@example.com",
                    "linkedin": "example.com/profile",
                },
                "experience": [],
                "education": [],
            },
            "personalInfo.linkedin",
            "URL must start with http:// or https://",
        ),
        (
            {
                "personalInfo": {"name": "Test User", "email": "test@example.com"},
                "experience": [
                    {
                        "company": "Example Co",
                        "title": "Developer",
                        "startDate": "2022-1",
                        "endDate": "2023-01",
                    }
                ],
                "education": [],
            },
            "experience.0.startDate",
            "Use YYYY-MM",
        ),
        (
            {
                "personalInfo": {"name": "Test User", "email": "test@example.com"},
                "experience": [
                    {
                        "company": "Example Co",
                        "title": "Developer",
                        "startDate": "2023-02",
                        "endDate": "2023-01",
                    }
                ],
                "education": [],
            },
            "experience.0.endDate",
            "End date cannot be before start date",
        ),
    ],
)
def test_post_validation_uses_fixed_plain_language_messages(
    client: TestClient,
    resume_payload: dict,
    field: str,
    message: str,
) -> None:
    response = client.post("/api/resume", json=resume_payload)

    assert response.status_code == 422
    body = response.json()
    assert any(
        error["field"] == field and error["message"] == message
        for error in body["errors"]
    )
    assert str(resume_payload) not in str(body)


def test_malformed_json_uses_body_field_and_fixed_message(client: TestClient) -> None:
    response = client.post(
        "/api/resume",
        content="{bad json",
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 422
    assert response.json() == {
        "errors": [
            {"field": "body", "message": "Request is not valid JSON"},
        ]
    }


def test_resume_values_never_appear_in_caplog_or_error_body(
    client: TestClient,
    caplog: pytest.LogCaptureFixture,
) -> None:
    fake_name = "ZZ-FAKE-NAME-123"
    caplog.set_level(logging.DEBUG)

    invalid = client.post(
        "/api/resume",
        json={
            "personalInfo": {"name": fake_name, "email": "invalid"},
            "experience": [],
            "education": [],
        },
    )
    valid = client.post(
        "/api/resume",
        json={
            "personalInfo": {"name": fake_name, "email": "test@example.com"},
            "experience": [],
            "education": [],
        },
    )

    assert invalid.status_code == 422
    assert valid.status_code == 200
    assert fake_name not in str(invalid.json())
    assert fake_name not in str(valid.json())
    assert all(fake_name not in record.getMessage() for record in caplog.records)


def test_unreadable_save_returns_409_and_preserves_file(
    client: TestClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    resume_path = tmp_path / "resume.json"
    resume_path.write_text("{invalid test data", encoding="utf-8")
    monkeypatch.setenv("RESUME_FILE", str(resume_path))

    response = client.post("/api/resume", json=valid_resume())

    assert response.status_code == 409
    assert response.json()["detail"] == "Saved resume file is unreadable"
    assert resume_path.read_text(encoding="utf-8") == "{invalid test data"


def test_pdf_contains_last_saved_resume_not_unsaved_fake_name(
    client: TestClient,
) -> None:
    saved = valid_resume()
    saved["personalInfo"]["name"] = "ZZ-SAVED-NAME-123"
    assert client.post("/api/resume", json=saved).status_code == 200

    response = client.get("/api/resume/pdf")

    assert response.status_code == 200
    assert b"ZZ-SAVED-NAME-123" in response.content
    assert b"ZZ-UNSAVED-NAME-456" not in response.content


def test_atomic_save_failure_returns_500_preserves_old_file(
    client: TestClient,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    resume_path = tmp_path / "resume.json"
    monkeypatch.setenv("RESUME_FILE", str(resume_path))
    assert client.post("/api/resume", json=valid_resume()).status_code == 200
    old_contents = resume_path.read_text(encoding="utf-8")

    def fail_replace(source: str | object, destination: str | object) -> None:
        raise OSError("simulated replace failure")

    monkeypatch.setattr(storage.os, "replace", fail_replace)
    updated = valid_resume()
    updated["personalInfo"]["name"] = "ZZ-UPDATED-NAME-789"
    response = client.post("/api/resume", json=updated)

    assert response.status_code == 500
    assert response.json()["detail"] == "Could not save resume"
    assert resume_path.read_text(encoding="utf-8") == old_contents


def test_get_root_passes_saved_and_unreadable_template_flags(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[dict[str, object]] = []

    def capture_template(request: object, name: str, context: dict[str, object]) -> object:
        del request, name
        captured.append(context)
        return main.HTMLResponse("<html></html>")

    monkeypatch.setattr(main.templates, "TemplateResponse", capture_template)

    first = client.get("/")
    assert first.status_code == 200
    assert captured[-1]["saved"] is False
    assert captured[-1]["unreadable"] is False

    assert client.post("/api/resume", json=valid_resume()).status_code == 200
    second = client.get("/")
    assert second.status_code == 200
    assert captured[-1]["saved"] is True
    assert captured[-1]["unreadable"] is False


def test_template_renders_empty_form_and_disables_pdf(client: TestClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert 'id="experience-rows"' in response.text
    assert 'id="education-rows"' in response.text
    assert 'class="entry-row experience-row"' in response.text
    assert 'class="entry-row education-row"' in response.text
    assert 'aria-disabled="true"' in response.text
    assert 'maxlength="100"' in response.text
    assert 'maxlength="254"' in response.text
    assert 'maxlength="2048"' in response.text
    assert 'maxlength="2000"' in response.text
    assert 'maxlength="1000"' in response.text
    assert '<script type="application/json" id="saved-resume">null</script>' in response.text


def test_template_embeds_saved_data_and_escapes_script_breakout(
    client: TestClient,
) -> None:
    resume = valid_resume()
    resume["personalInfo"]["name"] = "</script><script>alert('fake')</script>"
    resume["summary"] = "Test <summary> & details"
    assert client.post("/api/resume", json=resume).status_code == 200

    response = client.get("/")

    assert response.status_code == 200
    assert '<script type="application/json" id="saved-resume">' in response.text
    assert "</script><script>alert(" not in response.text
    assert "\\u003c/script\\u003e" in response.text
    assert "Test &lt;summary&gt; &amp; details" not in response.text
