import math
import re

from reportlab.lib.pagesizes import A4

from resume_builder.models import Resume
from resume_builder.pdf import render_resume_pdf


def make_resume(**updates: object) -> Resume:
    data: dict = {
        "personalInfo": {
            "name": "Test User",
            "email": "test@example.com",
            "phone": "555-0100",
            "location": "Test City",
            "linkedin": "https://example.com/test",
        },
        "summary": "Test summary",
        "skills": "Python, Testing",
        "experience": [
            {
                "company": "Example Co",
                "title": "Developer",
                "startDate": "2022-01",
                "endDate": "2024-02",
                "current": False,
                "description": "First line\nSecond line",
            }
        ],
        "education": [
            {
                "institution": "Example College",
                "degree": "BSc",
                "fieldOfStudy": "Computing",
                "startDate": "2018-09",
                "endDate": "2022-05",
            }
        ],
    }
    data.update(updates)
    return Resume.model_validate(data)


def test_pdf_is_a4_and_contains_selectable_text() -> None:
    pdf = render_resume_pdf(make_resume())
    page_box = re.search(
        rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]",
        pdf,
    )

    assert pdf.startswith(b"%PDF-")
    assert page_box is not None
    assert math.isclose(float(page_box.group(1)), A4[0], abs_tol=0.001)
    assert math.isclose(float(page_box.group(2)), A4[1], abs_tol=0.001)
    assert b"BT" in pdf
    assert b"Tj" in pdf or b"TJ" in pdf
    assert b"/Subtype /Image" not in pdf


def test_pdf_includes_sections_in_the_required_order() -> None:
    pdf_text = render_resume_pdf(make_resume()).decode("latin-1")
    section_positions = [
        pdf_text.index(section)
        for section in ("Test User", "Summary", "Skills", "Work Experience", "Education")
    ]

    assert section_positions == sorted(section_positions)


def test_pdf_formats_dates_and_keeps_description_line_breaks() -> None:
    pdf_text = render_resume_pdf(make_resume()).decode("latin-1")

    assert "Jan 2022 - Feb 2024" in pdf_text
    assert "Sep 2018 - May 2022" in pdf_text
    assert "First line" in pdf_text
    assert "Second line" in pdf_text


def test_current_role_uses_present_and_ignores_empty_sections() -> None:
    data = {
        "personalInfo": {"name": "Test User", "email": "test@example.com"},
        "experience": [
            {
                "company": "Example Co",
                "title": "Developer",
                "startDate": "2023-04",
                "endDate": "not-used",
                "current": True,
            }
        ],
        "education": [],
    }
    pdf_text = render_resume_pdf(Resume.model_validate(data)).decode("latin-1")

    assert "Apr 2023 - Present" in pdf_text
    assert "Summary" not in pdf_text
    assert "Skills" not in pdf_text
    assert "Education" not in pdf_text


def test_pdf_escapes_special_characters_in_resume_text() -> None:
    data = {
        "personalInfo": {"name": "Test <User> & Co", "email": "test@example.com"},
        "summary": "Use <tag> & keep it readable",
        "experience": [],
        "education": [],
    }
    pdf_text = render_resume_pdf(Resume.model_validate(data)).decode("latin-1")

    assert "Test <" in pdf_text
    assert "User" in pdf_text
    assert "> & Co" in pdf_text
    assert "Use <" in pdf_text
    assert "tag" in pdf_text
    assert "> & keep it readable" in pdf_text


def test_long_content_wraps_to_multiple_a4_pages() -> None:
    data = {
        "personalInfo": {"name": "Test User", "email": "test@example.com"},
        "experience": [
            {
                "company": f"Example Co {index}",
                "title": "Developer",
                "startDate": "2022-01",
                "endDate": "2023-01",
                "current": False,
                "description": "Long resume description. " * 70,
            }
            for index in range(10)
        ],
        "education": [],
    }
    pdf = render_resume_pdf(Resume.model_validate(data))

    assert len(re.findall(rb"/Type\s+/Page\b", pdf)) >= 2
