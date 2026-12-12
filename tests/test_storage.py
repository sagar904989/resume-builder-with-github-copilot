import json
import os
from pathlib import Path

import pytest

from resume_builder import storage
from resume_builder.models import Resume
from resume_builder.storage import (
    ResumeStorageError,
    UnreadableResumeError,
    delete_resume,
    load_resume,
    save_resume,
)


def valid_resume(name: str = "Test User") -> Resume:
    return Resume.model_validate(
        {
            "personalInfo": {"name": name, "email": "test@example.com"},
            "summary": "Sample test summary",
            "experience": [],
            "education": [],
        }
    )


def test_load_resume_returns_none_when_file_is_missing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("RESUME_FILE", str(tmp_path / "missing.json"))

    assert load_resume() is None


def test_save_resume_creates_parent_and_round_trips_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resume_path = tmp_path / "data" / "resume.json"
    monkeypatch.setenv("RESUME_FILE", str(resume_path))

    save_resume(valid_resume())
    loaded = load_resume()

    assert loaded is not None
    assert loaded.personal_info.name == "Test User"
    assert resume_path.exists()
    assert json.loads(resume_path.read_text(encoding="utf-8"))["personalInfo"]["name"] == "Test User"


@pytest.mark.parametrize(
    "contents",
    [
        b"{not json}",
        b"\xff",
        b'{"personalInfo":{"name":"Test User","email":"test@example.com"},"experience":[{"company":"Example Co"}]}',
    ],
)
def test_load_resume_rejects_invalid_json_or_model_data(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, contents: bytes
) -> None:
    resume_path = tmp_path / "resume.json"
    resume_path.write_bytes(contents)
    monkeypatch.setenv("RESUME_FILE", str(resume_path))

    with pytest.raises(UnreadableResumeError, match="Saved resume file is unreadable"):
        load_resume()


def test_save_resume_refuses_to_overwrite_unreadable_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resume_path = tmp_path / "resume.json"
    invalid_contents = "{corrupt test content"
    resume_path.write_text(invalid_contents, encoding="utf-8")
    monkeypatch.setenv("RESUME_FILE", str(resume_path))

    with pytest.raises(UnreadableResumeError):
        save_resume(valid_resume())

    assert resume_path.read_text(encoding="utf-8") == invalid_contents


def test_atomic_replace_uses_unique_temporary_files_in_target_directory(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resume_path = tmp_path / "resume.json"
    monkeypatch.setenv("RESUME_FILE", str(resume_path))
    original_replace = storage.os.replace
    replacement_sources: list[Path] = []

    def record_replace(source: str | os.PathLike[str], destination: str | os.PathLike[str]) -> None:
        source_path = Path(source)
        destination_path = Path(destination)
        assert source_path.parent == destination_path.parent
        assert source_path.exists()
        replacement_sources.append(source_path)
        original_replace(source, destination)

    monkeypatch.setattr(storage.os, "replace", record_replace)
    save_resume(valid_resume("Test User One"))
    save_resume(valid_resume("Test User Two"))

    assert len(replacement_sources) == 2
    assert replacement_sources[0] != replacement_sources[1]
    assert load_resume().personal_info.name == "Test User Two"


def test_failed_atomic_replace_preserves_old_file_and_cleans_temp_file(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resume_path = tmp_path / "resume.json"
    monkeypatch.setenv("RESUME_FILE", str(resume_path))
    save_resume(valid_resume("Original Test User"))
    original_contents = resume_path.read_text(encoding="utf-8")

    def fail_replace(source: str | os.PathLike[str], destination: str | os.PathLike[str]) -> None:
        raise OSError("simulated replace failure")

    monkeypatch.setattr(storage.os, "replace", fail_replace)

    with pytest.raises(ResumeStorageError, match="Could not save resume"):
        save_resume(valid_resume("Updated Test User"))

    assert resume_path.read_text(encoding="utf-8") == original_contents
    assert list(tmp_path.glob(".resume.json.*.tmp")) == []


def test_delete_resume_removes_readable_and_unreadable_files(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    resume_path = tmp_path / "resume.json"
    monkeypatch.setenv("RESUME_FILE", str(resume_path))
    resume_path.write_text("{invalid test data", encoding="utf-8")

    delete_resume()

    assert not resume_path.exists()
    delete_resume()


def test_resume_data_directory_is_git_ignored() -> None:
    gitignore = Path(".gitignore").read_text(encoding="utf-8")

    assert "data/" in gitignore.splitlines()
