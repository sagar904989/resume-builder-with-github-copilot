from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

from pydantic import ValidationError

from resume_builder.models import Resume


class UnreadableResumeError(Exception):
    """The saved file cannot be parsed as a valid resume."""


class ResumeStorageError(Exception):
    """A resume storage operation failed."""


def get_resume_path() -> Path:
    configured_path = os.environ.get("RESUME_FILE")
    if configured_path:
        return Path(configured_path)
    return Path("data") / "resume.json"


def load_resume() -> Resume | None:
    path = get_resume_path()
    try:
        contents = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None
    except (OSError, UnicodeDecodeError) as error:
        raise UnreadableResumeError("Saved resume file is unreadable.") from error

    try:
        payload = json.loads(contents)
        return Resume.model_validate(payload)
    except (json.JSONDecodeError, ValidationError) as error:
        raise UnreadableResumeError("Saved resume file is unreadable.") from error


def save_resume(resume: Resume) -> None:
    load_resume()
    path = get_resume_path()
    temporary_path: Path | None = None

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            json.dump(
                resume.model_dump(mode="json", by_alias=True),
                temporary_file,
                ensure_ascii=False,
                indent=2,
            )
            temporary_file.write("\n")
            temporary_file.flush()
            os.fsync(temporary_file.fileno())

        os.replace(temporary_path, path)
        temporary_path = None
    except (OSError, UnicodeError, TypeError, ValueError) as error:
        raise ResumeStorageError("Could not save resume.") from error
    finally:
        if temporary_path is not None:
            try:
                temporary_path.unlink(missing_ok=True)
            except OSError as error:
                raise ResumeStorageError("Could not clean up temporary resume file.") from error


def delete_resume() -> None:
    try:
        get_resume_path().unlink(missing_ok=True)
    except OSError as error:
        raise ResumeStorageError("Could not delete saved resume.") from error
