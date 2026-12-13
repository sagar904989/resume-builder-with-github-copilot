# Resume Builder

**Stage:** 4 - Implementation Plan
**Status:** approved
**Date:** 2026-12-13
**Approved by:** Human

## Requirements

- Python 3.11 or newer
- `pip`

## Setup

From the repository root, create and activate a virtual environment, then install the pinned dependencies:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run locally

From the repository root:

```powershell
python -m uvicorn resume_builder.main:app --app-dir src --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000/`.

The app binds only to `127.0.0.1`. Resume data is stored locally in `data/resume.json` unless `RESUME_FILE` overrides the path.
