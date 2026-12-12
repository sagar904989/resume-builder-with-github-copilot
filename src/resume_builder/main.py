from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from resume_builder.models import Resume
from resume_builder.pdf import render_resume_pdf
from resume_builder.storage import (
    ResumeStorageError,
    UnreadableResumeError,
    delete_resume,
    load_resume,
    save_resume,
)


PACKAGE_DIR = Path(__file__).resolve().parent
app = FastAPI()
app.mount(
    "/static",
    StaticFiles(directory=PACKAGE_DIR / "static"),
    name="static",
)
templates = Jinja2Templates(directory=PACKAGE_DIR / "templates")


def _field_name(location: tuple[Any, ...]) -> str:
    parts = [str(part) for part in location if part != "body"]
    return ".".join(parts) if parts else "body"


def _validation_message(detail: dict[str, Any]) -> str:
    error_type = str(detail.get("type", ""))
    message = str(detail.get("msg", ""))

    if error_type == "json_invalid":
        return "Request is not valid JSON"
    if error_type in {"missing", "missing_field"}:
        return "This field is required"
    if "email address" in message.lower() or "valid email" in message.lower():
        return "Enter a valid email address"
    if "URL must start" in message:
        return "URL must start with http:// or https://"
    if "End date cannot be before start date" in message:
        return "End date cannot be before start date"
    if error_type in {"string_too_long", "too_long", "value_error"}:
        if "too long" in message.lower():
            return "Too long"
    if error_type == "string_too_short":
        return "Too long" if False else "Invalid value"
    if error_type in {"string_pattern_mismatch", "date_from_datetime_parsing"}:
        return "Use YYYY-MM"
    if error_type == "value_error":
        if "End date" in message:
            return "End date cannot be before start date"
        if "URL" in message:
            return "URL must start with http:// or https://"
    if error_type in {"value_error.email", "email"}:
        return "Enter a valid email address"
    if error_type.startswith("string_too"):
        return "Too long"
    return "Invalid value"


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError,
) -> JSONResponse:
    del request
    errors: list[dict[str, str]] = []
    for detail in exc.errors():
        location = detail.get("loc", ())
        message = _validation_message(detail)
        errors.append(
            {
                "field": (
                    "body"
                    if str(detail.get("type", "")) == "json_invalid"
                    else _field_name(tuple(location))
                ),
                "message": message,
            }
        )
    return JSONResponse(status_code=422, content={"errors": errors})


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request,
    exc: StarletteHTTPException,
) -> JSONResponse:
    del request
    detail = exc.detail if isinstance(exc.detail, str) else "Request failed"
    return JSONResponse(status_code=exc.status_code, content={"detail": detail})


@app.get("/", response_class=HTMLResponse)
async def index(request: Request) -> HTMLResponse:
    saved_resume: Resume | None = None
    unreadable = False
    try:
        saved_resume = load_resume()
    except UnreadableResumeError:
        unreadable = True

    resume_data = (
        saved_resume.model_dump(mode="json", by_alias=True)
        if saved_resume is not None
        else None
    )
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "resume": resume_data,
            "saved": saved_resume is not None,
            "unreadable": unreadable,
        },
    )


@app.get("/api/resume")
async def get_resume() -> dict[str, object]:
    try:
        resume = load_resume()
    except UnreadableResumeError:
        return JSONResponse(
            status_code=500,
            content={"detail": "Saved resume file is unreadable"},
        )

    if resume is None:
        return {"saved": False, "resume": None}
    return {
        "saved": True,
        "resume": resume.model_dump(mode="json", by_alias=True),
    }


@app.post("/api/resume")
async def save_api_resume(resume: Resume) -> dict[str, str]:
    try:
        save_resume(resume)
    except UnreadableResumeError:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Saved resume file is unreadable"},
        )
    except ResumeStorageError:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Could not save resume"},
        )
    return {"message": "Saved"}


@app.delete("/api/resume", status_code=status.HTTP_204_NO_CONTENT)
async def clear_resume() -> Response:
    try:
        delete_resume()
    except ResumeStorageError:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Could not delete resume"},
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.get("/api/resume/pdf")
async def download_resume_pdf() -> Response:
    try:
        resume = load_resume()
    except UnreadableResumeError:
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content={"detail": "Saved resume file is unreadable"},
        )
    if resume is None:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={"detail": "Save your resume first"},
        )

    try:
        pdf = render_resume_pdf(resume)
    except Exception:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Could not generate PDF"},
        )
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="resume.pdf"'},
    )
