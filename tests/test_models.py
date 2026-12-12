import pytest
from pydantic import ValidationError

from resume_builder.models import Resume


def valid_resume() -> dict:
    return {
        "personalInfo": {"name": "Test User", "email": "test@example.com"},
        "experience": [],
        "education": [],
    }


def valid_experience(**overrides: str | bool) -> dict:
    entry = {
        "company": "Example Co",
        "title": "Developer",
        "startDate": "2022-01",
        "endDate": "2023-02",
        "current": False,
    }
    entry.update(overrides)
    return entry


def valid_education(**overrides: str) -> dict:
    entry = {
        "institution": "Example College",
        "degree": "BSc",
        "fieldOfStudy": "Computing",
        "startDate": "2018-09",
        "endDate": "2022-05",
    }
    entry.update(overrides)
    return entry


def test_resume_trims_values_and_normalizes_empty_optional_fields() -> None:
    data = valid_resume()
    data["personalInfo"].update(
        {"name": "  Test User  ", "email": " test@example.com ", "phone": " "}
    )
    data["summary"] = "  Summary text  "

    resume = Resume.model_validate(data)

    assert resume.personal_info.name == "Test User"
    assert str(resume.personal_info.email) == "test@example.com"
    assert resume.personal_info.phone is None
    assert resume.summary == "Summary text"


@pytest.mark.parametrize(
    "personal_info",
    [
        {"email": "test@example.com"},
        {"name": "Test User"},
        {"name": "  ", "email": "test@example.com"},
        {"name": "Test User", "email": "not-an-email"},
    ],
)
def test_personal_info_rejects_missing_or_invalid_required_values(
    personal_info: dict,
) -> None:
    data = valid_resume()
    data["personalInfo"] = personal_info

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("linkedin", "example.com/profile"),
        ("website", "ftp://example.com"),
    ],
)
def test_personal_info_rejects_urls_without_http_scheme(field: str, value: str) -> None:
    data = valid_resume()
    data["personalInfo"][field] = value

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("name", "N" * 101),
        ("email", "a" * 243 + "@example.com"),
        ("phone", "1" * 31),
        ("location", "L" * 101),
        ("linkedin", "https://" + "a" * 2041),
        ("website", "https://" + "w" * 2041),
    ],
)
def test_personal_info_enforces_field_length_limits(field: str, value: str) -> None:
    data = valid_resume()
    data["personalInfo"][field] = value

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


@pytest.mark.parametrize(
    "date_value",
    ["2022-00", "2022-13", "22-01", "2022-1", "2022/01"],
)
def test_experience_rejects_invalid_month_dates(date_value: str) -> None:
    data = valid_resume()
    data["experience"] = [valid_experience(startDate=date_value)]

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


def test_experience_rejects_end_date_before_start_date() -> None:
    data = valid_resume()
    data["experience"] = [valid_experience(startDate="2023-01", endDate="2022-12")]

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


def test_current_experience_ignores_posted_end_date_and_stores_none() -> None:
    data = valid_resume()
    data["experience"] = [valid_experience(current=True, endDate="not-a-date")]

    resume = Resume.model_validate(data)

    assert resume.experience[0].end_date is None


def test_non_current_experience_requires_end_date() -> None:
    data = valid_resume()
    data["experience"] = [valid_experience(endDate="")]

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


def test_education_end_date_is_optional_and_ordered() -> None:
    data = valid_resume()
    data["education"] = [valid_education(endDate="")]

    resume = Resume.model_validate(data)

    assert resume.education[0].end_date is None

    data["education"] = [
        valid_education(startDate="2022-01", endDate="2021-12")
    ]
    with pytest.raises(ValidationError):
        Resume.model_validate(data)


def test_blank_rows_are_removed_after_trimming() -> None:
    data = valid_resume()
    data["experience"] = [
        {
            "company": " ",
            "title": "",
            "startDate": "",
            "endDate": "",
            "current": False,
            "description": " ",
        }
    ]
    data["education"] = [
        {
            "institution": "",
            "degree": " ",
            "fieldOfStudy": "",
            "startDate": "",
            "endDate": "",
        }
    ]

    resume = Resume.model_validate(data)

    assert resume.experience == []
    assert resume.education == []


def test_partially_filled_rows_fail_required_field_validation() -> None:
    data = valid_resume()
    data["experience"] = [{"company": "Example Co"}]
    data["education"] = [{"institution": "Example College"}]

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


def test_current_checkbox_alone_is_not_a_blank_row() -> None:
    data = valid_resume()
    data["experience"] = [{"current": True}]

    with pytest.raises(ValidationError) as error:
        Resume.model_validate(data)

    assert any("company" in str(item["loc"]) for item in error.value.errors())


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("summary", "S" * 2001),
        ("skills", "S" * 1001),
    ],
)
def test_resume_enforces_summary_and_skills_limits(field: str, value: str) -> None:
    data = valid_resume()
    data[field] = value

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


@pytest.mark.parametrize(
    ("section", "row", "field", "value"),
    [
        ("experience", valid_experience(), "company", "C" * 101),
        ("experience", valid_experience(), "title", "T" * 101),
        ("experience", valid_experience(), "description", "D" * 2001),
        ("education", valid_education(), "institution", "I" * 101),
        ("education", valid_education(), "degree", "D" * 101),
        ("education", valid_education(), "fieldOfStudy", "F" * 101),
    ],
)
def test_entry_sections_enforce_field_length_limits(
    section: str, row: dict, field: str, value: str
) -> None:
    data = valid_resume()
    row[field] = value
    data[section] = [row]

    with pytest.raises(ValidationError):
        Resume.model_validate(data)


def test_resume_rejects_more_than_ten_entries_per_section() -> None:
    data = valid_resume()
    data["experience"] = [valid_experience() for _ in range(11)]
    data["education"] = [valid_education() for _ in range(11)]

    with pytest.raises(ValidationError):
        Resume.model_validate(data)
