from __future__ import annotations

from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    ValidationInfo,
    field_validator,
    model_validator,
)


_MONTH_PATTERN = r"^\d{4}-(0[1-9]|1[0-2])$"


def _trim_strings(value: Any) -> Any:
    if isinstance(value, str):
        return value.strip()
    if isinstance(value, list):
        return [_trim_strings(item) for item in value]
    if isinstance(value, dict):
        return {key: _trim_strings(item) for key, item in value.items()}
    return value


def _empty_to_none(value: Any) -> Any:
    if value == "":
        return None
    return value


class ResumeModel(BaseModel):
    model_config = ConfigDict(extra="forbid", populate_by_name=True)

    @model_validator(mode="before")
    @classmethod
    def trim_text_values(cls, value: Any) -> Any:
        return _trim_strings(value)


class PersonalInfo(ResumeModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr = Field(max_length=254)
    phone: str | None = Field(default=None, max_length=30)
    location: str | None = Field(default=None, max_length=100)
    linkedin: str | None = Field(default=None, max_length=2048)
    website: str | None = Field(default=None, max_length=2048)

    @field_validator("phone", "location", "linkedin", "website", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: Any) -> Any:
        return _empty_to_none(value)

    @field_validator("linkedin", "website")
    @classmethod
    def validate_web_urls(cls, value: str | None) -> str | None:
        if value is not None and not value.startswith(("http://", "https://")):
            raise ValueError("URL must start with http:// or https://")
        return value


class WorkExperience(ResumeModel):
    company: str = Field(min_length=1, max_length=100)
    title: str = Field(min_length=1, max_length=100)
    start_date: str = Field(alias="startDate", pattern=_MONTH_PATTERN)
    current: bool = False
    end_date: str | None = Field(
        default=None,
        alias="endDate",
        pattern=_MONTH_PATTERN,
        validate_default=True,
    )
    description: str | None = Field(default=None, max_length=2000)

    @field_validator("end_date", mode="before")
    @classmethod
    def ignore_end_date_for_current_role(cls, value: Any, info: ValidationInfo) -> Any:
        if info.data.get("current") is True:
            return None
        return _empty_to_none(value)

    @field_validator("end_date")
    @classmethod
    def validate_end_date(
        cls, value: str | None, info: ValidationInfo
    ) -> str | None:
        if info.data.get("current") is True:
            return None
        if value is None:
            raise ValueError("End date is required unless this is a current role")
        start_date = info.data.get("start_date")
        if start_date is not None and value < start_date:
            raise ValueError("End date cannot be before start date")
        return value

    @field_validator("description", mode="before")
    @classmethod
    def normalize_description(cls, value: Any) -> Any:
        return _empty_to_none(value)


class Education(ResumeModel):
    institution: str = Field(min_length=1, max_length=100)
    degree: str = Field(min_length=1, max_length=100)
    field_of_study: str | None = Field(
        default=None,
        alias="fieldOfStudy",
        max_length=100,
    )
    start_date: str = Field(alias="startDate", pattern=_MONTH_PATTERN)
    end_date: str | None = Field(default=None, alias="endDate", pattern=_MONTH_PATTERN)

    @field_validator("field_of_study", "end_date", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: Any) -> Any:
        return _empty_to_none(value)

    @field_validator("end_date")
    @classmethod
    def validate_end_date(
        cls, value: str | None, info: ValidationInfo
    ) -> str | None:
        start_date = info.data.get("start_date")
        if value is not None and start_date is not None and value < start_date:
            raise ValueError("End date cannot be before start date")
        return value


class Resume(ResumeModel):
    personal_info: PersonalInfo = Field(alias="personalInfo")
    summary: str | None = Field(default=None, max_length=2000)
    skills: str | None = Field(default=None, max_length=1000)
    experience: list[WorkExperience] = Field(default_factory=list, max_length=10)
    education: list[Education] = Field(default_factory=list, max_length=10)

    @field_validator("summary", "skills", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: Any) -> Any:
        return _empty_to_none(value)

    @model_validator(mode="before")
    @classmethod
    def remove_blank_entries(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value

        normalized = _trim_strings(value)
        row_text_fields = {
            "experience": ("company", "title", "startDate", "endDate", "description"),
            "education": ("institution", "degree", "fieldOfStudy", "startDate", "endDate"),
        }
        for field_name, text_fields in row_text_fields.items():
            rows = normalized.get(field_name)
            if isinstance(rows, list):
                normalized[field_name] = [
                    row
                    for row in rows
                    if not (
                        isinstance(row, dict)
                        and row.get("current", False) is False
                        and all(not row.get(text_field) for text_field in text_fields)
                    )
                ]
        return normalized
