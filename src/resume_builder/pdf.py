from __future__ import annotations

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from resume_builder.models import Education, Resume, WorkExperience


_MONTH_NAMES = (
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "May",
    "Jun",
    "Jul",
    "Aug",
    "Sep",
    "Oct",
    "Nov",
    "Dec",
)


def _escaped_text(value: str) -> str:
    escaped = escape(value)
    return escaped.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br/>")


def _format_month(value: str) -> str:
    year, month = value.split("-")
    return f"{_MONTH_NAMES[int(month) - 1]} {year}"


def _date_range(start: str, end: str | None) -> str:
    formatted_start = _format_month(start)
    if end is None:
        return formatted_start
    return f"{formatted_start} - {_format_month(end)}"


def _work_date_range(entry: WorkExperience) -> str:
    if entry.current:
        return f"{_format_month(entry.start_date)} - Present"
    return _date_range(entry.start_date, entry.end_date)


def _section_header(title: str, style: ParagraphStyle) -> KeepTogether:
    return KeepTogether(
        [
            Paragraph(title, style),
            HRFlowable(
                width="100%",
                thickness=0.5,
                color=colors.black,
                spaceBefore=1,
                spaceAfter=5,
            ),
        ]
    )


def _entry_row(
    left_text: str,
    right_text: str,
    body_style: ParagraphStyle,
    date_style: ParagraphStyle,
    content_width: float,
) -> Table:
    row = Table(
        [
            [
                Paragraph(left_text, body_style),
                Paragraph(_escaped_text(right_text), date_style),
            ]
        ],
        colWidths=[content_width - 105, 105],
    )
    row.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )
    return row


def _work_entry_flowables(
    entry: WorkExperience,
    body_style: ParagraphStyle,
    date_style: ParagraphStyle,
    content_width: float,
) -> list[object]:
    title_and_company = (
        f"<b>{escape(entry.title)}</b> - {escape(entry.company)}"
    )
    flowables: list[object] = [
        _entry_row(
            title_and_company,
            _work_date_range(entry),
            body_style,
            date_style,
            content_width,
        )
    ]
    if entry.description:
        flowables.append(Paragraph(_escaped_text(entry.description), body_style))
        flowables.append(Spacer(1, 4))
    return flowables


def _education_entry_flowables(
    entry: Education,
    body_style: ParagraphStyle,
    date_style: ParagraphStyle,
    content_width: float,
) -> list[object]:
    degree_parts = [entry.degree]
    if entry.field_of_study:
        degree_parts.append(entry.field_of_study)
    degree_parts.append(entry.institution)
    degree_and_institution = " - ".join(escape(part) for part in degree_parts)
    flowables: list[object] = [
        _entry_row(
            degree_and_institution,
            _date_range(entry.start_date, entry.end_date),
            body_style,
            date_style,
            content_width,
        ),
        Spacer(1, 4),
    ]
    return flowables


def render_resume_pdf(resume: Resume) -> bytes:
    output = BytesIO()
    margin = 20 * mm
    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
        pageCompression=0,
        title="Resume",
        author="Resume Builder",
    )
    content_width = A4[0] - 2 * margin
    name_style = ParagraphStyle(
        "ResumeName",
        fontName="Helvetica",
        fontSize=22,
        leading=26,
        textColor=colors.black,
        spaceAfter=3,
    )
    body_style = ParagraphStyle(
        "ResumeBody",
        fontName="Helvetica",
        fontSize=9.5,
        leading=12,
        textColor=colors.black,
        spaceAfter=3,
    )
    date_style = ParagraphStyle(
        "ResumeDate",
        parent=body_style,
        alignment=TA_RIGHT,
        fontSize=8.5,
        leading=11,
    )
    section_style = ParagraphStyle(
        "ResumeSection",
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=colors.black,
        spaceBefore=8,
        spaceAfter=0,
    )

    story: list[object] = [Paragraph(_escaped_text(resume.personal_info.name), name_style)]
    contact_details = [
        str(value)
        for value in (
            resume.personal_info.email,
            resume.personal_info.phone,
            resume.personal_info.location,
            resume.personal_info.linkedin,
            resume.personal_info.website,
        )
        if value
    ]
    if contact_details:
        story.append(Paragraph(_escaped_text(" | ".join(contact_details)), body_style))

    if resume.summary:
        story.extend(
            [
                _section_header("Summary", section_style),
                Paragraph(_escaped_text(resume.summary), body_style),
            ]
        )
    if resume.skills:
        story.extend(
            [
                _section_header("Skills", section_style),
                Paragraph(_escaped_text(resume.skills), body_style),
            ]
        )
    if resume.experience:
        story.append(_section_header("Work Experience", section_style))
        for entry in resume.experience:
            story.extend(
                _work_entry_flowables(
                    entry,
                    body_style,
                    date_style,
                    content_width,
                )
            )
    if resume.education:
        story.append(_section_header("Education", section_style))
        for entry in resume.education:
            story.extend(
                _education_entry_flowables(
                    entry,
                    body_style,
                    date_style,
                    content_width,
                )
            )

    document.build(story)
    return output.getvalue()
