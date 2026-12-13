# Resume Builder: an Agentic SDLC Demo

A small, local web app. One user fills in a resume form, saves it, and downloads an A4 PDF. It was built with an **agentic SDLC pipeline** driven by GitHub Copilot, with a **human approval gate (HITL)** at each of 8 stages.

- **Stack:** Python 3.11+, FastAPI, Pydantic, Jinja, vanilla JavaScript, ReportLab
- **Scope:** two features (form with save, PDF download), single user, `127.0.0.1` only, no login
- **Status:** all 8 SDLC stages approved, 70 automated tests

---

## 1. Quick start

**Git Bash (Windows) or macOS / Linux**

```bash
git clone https://github.com/sagar904989/resume-builder-with-github-copilot.git
cd resume-builder-with-github-copilot
python -m venv .venv
source .venv/Scripts/activate        # Git Bash on Windows
# source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt
python -m uvicorn --app-dir src resume_builder.main:app --host 127.0.0.1 --port 8000
```

**Windows PowerShell**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn --app-dir src resume_builder.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>. The app binds to `127.0.0.1` only.

| Task | Command |
|---|---|
| Run tests | `python -m pytest -q` |
| Change the data file | `export RESUME_FILE=/tmp/resume.json` before starting (PowerShell: `$env:RESUME_FILE="..."`) |
| Default data file | `./data/resume.json` (git-ignored, contains PII) |
| Use another port | change `--port 8000` |

---

## 2. What the app does

| Feature | Behavior |
|---|---|
| Resume form | Personal info, summary, skills, work experience, education. Add/remove rows (max 10 each). One empty row always remains. Fully blank rows are ignored on Save. |
| Save | Validates on the server, then saves one resume to a local JSON file with an atomic replace. No autosave. |
| Restore | Saved data reloads after a page refresh or an app restart. |
| Clear Resume | Confirm dialog, then deletes the saved file (even an unreadable one) and resets the form. |
| Download PDF | A4 portrait, selectable text, fixed layout, last **saved** resume only. Disabled when nothing is saved. |

**Limits and rules at a glance** (full text in `docs/requirements.md`)

| Area | Rule |
|---|---|
| Required | Name, email. Each experience: company, title, start date, and an end date unless "I currently work here" is ticked. Each education: institution, degree, start date. |
| Optional | Phone, location, LinkedIn, website, summary, skills, descriptions, field of study, education end date. |
| Length limits | 100: name, location, company, title, institution, degree, field of study. 30: phone. 254: email. 2,048: LinkedIn/website. 1,000: skills. 2,000: summary and descriptions. |
| Formats | Dates `YYYY-MM`, end date not before start. URLs start with `http://` or `https://`. Text is trimmed. |
| Errors | Field-level, plain language, never repeat what the user typed. Nothing is saved on error. |
| Browsers | Current desktop Chrome and Edge only. |
| Performance targets | Form load < 1 s, Save < 500 ms, PDF download < 3 s (1 to 2 pages). Measured manually (see section 7). |

**Out of scope:** multiple templates, AI suggestions, ATS scoring, LinkedIn or resume import, accounts, multi-user, cloud, DOCX, Letter size, reordering entries, photo upload, multiple languages, non-Latin or right-to-left text, sharing or emailing, database server, recovery UI for corrupt files, unsaved-changes warning, Safari.

---

## 3. The agentic workflow

### 3.1 End to end: requirement to pull request

```mermaid
flowchart TD
    A["User story<br/>.sdlc/input/user-story.md"] --> B["1 Requirements<br/>docs/requirements.md"]
    B -->|human APPROVE + commit| C["2 Architecture<br/>docs/architecture.md"]
    C -->|human APPROVE + commit| D["3 Design review<br/>docs/design-review.md"]
    D -->|human APPROVE + commit| E["4 Implementation plan<br/>docs/impl-plan.md"]
    E -->|human APPROVE + commit| F["5 Implementation<br/>one task at a time"]
    F --> F1["Copilot writes code + tests<br/>marks task in_review and stops"]
    F1 --> F2{"Human checks<br/>git status, git diff, pytest"}
    F2 -->|APPROVE: commit by name| F
    F2 -->|REVISE| F1
    F -->|all tasks done, final APPROVE| G["6 Code review<br/>docs/code-review.md"]
    G -->|fixes approved| H["7 Verification<br/>docs/verification.md"]
    H -->|browser checks and timings recorded by human| I["8 PR description<br/>docs/pr-description.md"]
    I -->|human APPROVE| J["Human pushes branch<br/>and opens PR to main"]
    J --> K["Review and merge"]
```

Copilot never moves to the next stage, pushes, opens or merges a PR on its own. Each box ends in a human decision.

| # | Stage | Command | Output |
|---|---|---|---|
| 1 | Requirements | `/stage-1-requirements` | `docs/requirements.md` |
| 2 | Architecture | `/stage-2-architecture` | `docs/architecture.md` |
| 3 | Design review | `/stage-3-design-review` | `docs/design-review.md` (plus architecture edits) |
| 4 | Implementation plan | `/stage-4-impl-plan` | `docs/impl-plan.md` |
| 5 | Implementation | `/stage-5-implementation` | `src/`, `tests/` (one task at a time) |
| 6 | Code review | `/stage-6-code-review` | `docs/code-review.md` |
| 7 | Verification | `/stage-7-verify` | `docs/verification.md` |
| 8 | PR | `/stage-8-pr` | `docs/pr-description.md` |

`/sdlc-orchestrator` (optional skill, if installed) shows the status table and runs only the next pending stage.

### 3.2 The HITL loop (same for every stage)

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> in_review: Copilot drafts the artifact
    in_review --> approved: human replies APPROVE
    in_review --> in_review: human replies REVISE with feedback
    in_review --> rejected: human replies REJECT
    rejected --> in_review: Copilot redrafts
    approved --> [*]
```

```mermaid
sequenceDiagram
    actor H as Human
    participant C as Copilot (stage skill)
    participant F as docs/*.md
    participant S as .sdlc/state.json

    H->>C: /stage-N-name
    C->>S: read state, check previous stage is approved
    C->>H: clarifying questions (stages 1 and 2)
    H->>C: answers
    C->>F: write the artifact
    C->>S: set stage N = in_review
    C->>H: summary, decisions, open questions
    alt APPROVE
        H->>C: APPROVE
        C->>S: stage N = approved, current_stage = N+1
        H->>H: git diff, then commit by name
    else REVISE
        H->>C: REVISE: feedback
        C->>F: update artifact
        C->>H: new summary
    end
```

### 3.3 Building blocks

```mermaid
flowchart TB
    subgraph Rules["Rules Copilot always follows"]
        CI[".github/copilot-instructions.md<br/>HITL contract"]
        INS[".github/instructions/*.md<br/>rules for src, tests, docs"]
    end
    subgraph Stages["Stage runners"]
        SK[".github/skills/stage-N-*/SKILL.md<br/>the /stage-N commands"]
        AG[".github/agents/*.agent.md<br/>role and process per stage"]
        SK -->|reads by path| AG
    end
    subgraph Shared["Shared skills"]
        HG["hitl-gate"]
        DT["doc-templates"]
        RC["review-checklist"]
    end
    subgraph State["State and enforcement"]
        ST[".sdlc/state.json<br/>stage status"]
        HK[".github/hooks/hitl-gate.json<br/>scripts/gate-check.sh"]
    end
    SK --> HG
    SK --> ST
    HK -->|reads| ST
    CI --> SK
    INS --> SK
```

| Building block | Purpose |
|---|---|
| `copilot-instructions.md` | Global rules: the 8 stages, the HITL contract, no PII in code or logs. |
| `skills/stage-N-*` | The slash commands you run. Each reads its agent file and follows the HITL protocol. |
| `agents/*.agent.md` | Role and process for each stage (9 files: 8 stages plus the orchestrator). |
| `skills/hitl-gate`, `doc-templates`, `review-checklist` | Shared approval protocol, document templates, review checklist. |
| `instructions/*.md` | Path-scoped rules for `src/`, `tests/` and `docs/`. |
| `.sdlc/state.json` | The single source of truth for stage status. |
| `hooks/hitl-gate.json` + `scripts/gate-check.sh` | A pre-tool-use hook that denies writes to `src/` and `tests/` until Stages 1 to 4 are approved. See section 6. |

**The gate has limits.** It checks Stages 1 to 4 only, and it can't see writes made through the shell tool. From Stage 5 on, your own check after each task is the real control.

### 3.4 Stage 5 task plan

```mermaid
flowchart LR
    T1["T-01 HITL gate"] --> T2["T-02 project setup"]
    T2 --> T3["T-03 models"]
    T3 --> T4["T-04 storage"]
    T3 --> T5["T-05 PDF"]
    T3 --> T6["T-06 API routes"]
    T4 --> T6
    T5 --> T6
    T6 --> T7["T-07 form template"]
    T7 --> T8["T-08 app.js"]
    T6 --> T9["T-09 README"]
    T8 --> T9
```

Performance measurement (NFR-12 to NFR-14) is a Stage 7 manual task, not part of this loop.

---

## 4. How the app works

```mermaid
flowchart LR
    Browser["Chrome / Edge"] -->|GET /| Page["Jinja form page"]
    Browser -->|"GET, POST, DELETE"| API["FastAPI<br/>main.py"]
    API --> Models["Pydantic models<br/>models.py"]
    API --> Store["JSON storage<br/>storage.py"]
    API --> PDF["ReportLab<br/>pdf.py"]
    Store --> File[("data/resume.json")]
```

| File | Role |
|---|---|
| `src/resume_builder/main.py` | Routes, template rendering, safe 422 error handler |
| `src/resume_builder/models.py` | Validation: required fields, limits, URLs, `YYYY-MM` dates, blank-row handling |
| `src/resume_builder/storage.py` | Atomic JSON save, unreadable-file detection, delete |
| `src/resume_builder/pdf.py` | A4 PDF with escaped text and page wrapping |
| `src/resume_builder/templates/index.html` | The form. Saved data is embedded with `\|tojson` in a `<script type="application/json">` block. |
| `src/resume_builder/static/app.js` | Add/remove rows, field errors, Clear Resume, current-role behavior |

| Endpoint | Success | Errors |
|---|---|---|
| `GET /` | 200 HTML (also for a missing or unreadable file) | |
| `GET /api/resume` | 200 | 500 unreadable file |
| `POST /api/resume` | 200 "Saved" | 422 field errors, 409 unreadable file, 500 write failure |
| `DELETE /api/resume` | 204 (missing, valid or unreadable file) | 500 |
| `GET /api/resume/pdf` | 200 `resume.pdf` | 404 "Save your resume first", 409 unreadable, 500 |

Validation errors return `{"errors":[{"field":"...","message":"..."}]}`. Malformed JSON returns 422 in the same shape.

---

## 5. Onboarding: from zero to a merged change

### 5.1 Prerequisites

| Tool | Why |
|---|---|
| Python 3.11+ | Runtime (tested on 3.15.2 only) |
| Git, and Git Bash on Windows | Commits, and running `scripts/*.sh` |
| `jq` | Needed by `gate-check.sh` (`winget install jqlang.jq`) |
| GitHub Copilot CLI (and/or VS Code with Copilot) | Runs the `/stage-N` skills |
| Chrome or Edge | Manual checks in Stages 6 and 7 |

### 5.2 Set up and verify

```bash
git clone <repo-url> && cd resume-builder-with-github-copilot
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements.txt
python -m pytest -q                    # expect 70 passed
bash scripts/verify-setup.sh | tail    # checks agents, skills, state.json
jq -r '.stages | to_entries[] | "Stage \(.key) \(.value.status)"' .sdlc/state.json
```

### 5.3 Read in this order

1. `.sdlc/input/user-story.md`
2. `docs/requirements.md`
3. `docs/architecture.md`
4. `docs/design-review.md`
5. `docs/impl-plan.md`
6. `docs/code-review.md`, `docs/verification.md`, `docs/pr-description.md`

### 5.4 Run a change through the pipeline

1. **Check the state:** `jq . .sdlc/state.json`, or `/sdlc-orchestrator`.
2. **Start or reopen a stage.** To change a requirement, update the user story, then run `/stage-1-requirements` and answer the questions.
3. **Read the artifact before you approve.** Open the file, not just the summary.
4. **Reply** `APPROVE`, `REVISE: <what is wrong>` or `REJECT`.
5. **Check what changed:**
   ```bash
   git diff .sdlc/state.json   # one stage flips, current_stage +1, next stage stays pending
   git status --short
   ```
6. **Commit by name.** Don't use `git add .`.
   ```bash
   git add docs/requirements.md .sdlc/state.json
   git commit -m "docs(stage-1): requirements approved"
   ```
7. **Stages 2 to 4:** repeat steps 3 to 6.
8. **Stage 5:** one task per run. After each task:
   ```bash
   git status --short src tests    # only that task's files
   python -m pytest -q
   ```
9. **Stages 6 and 7:** do the browser checks yourself and record real timings in `docs/verification.md`. Never let the agent mark a check as passed from reading code.
10. **Stage 8:** Copilot drafts the PR text. You push the branch (`feature/resume-builder`) and open the PR to `main` on GitHub.

### 5.5 Rules

- Never approve from a summary alone. Copilot wrote both the code and the tests.
- Don't edit `state.json` by hand, unless you are fixing a drifted state. Commit that fix on its own.
- Use fake data only (`Test User`, `test@example.com`). Resume data is PII.
- Don't commit `.env`, `data/`, `.venv/` or `.sdlc/hook-debug.log`.
- Don't add anything listed under Out of Scope in `docs/requirements.md`.

---

## 6. The HITL hook: activate and deactivate

The hook is `.github/hooks/hitl-gate.json`. It runs `scripts/gate-check.sh` before each Copilot tool call. Run these in Git Bash from the repo root, then **restart the Copilot CLI** so it reloads the hook.

```bash
ls .github/hooks      # hitl-gate.json = active, hitl-gate.json.disabled = inactive

# Deactivate
mv .github/hooks/hitl-gate.json .github/hooks/hitl-gate.json.disabled

# Activate
mv .github/hooks/hitl-gate.json.disabled .github/hooks/hitl-gate.json
```

**Test the script without the CLI** (fake state where Stage 4 is not approved):

```bash
printf '{"stages":{"1":{"status":"approved"},"2":{"status":"approved"},"3":{"status":"approved"},"4":{"status":"in_review"}}}' > /tmp/s.json
echo '{"toolName":"create","toolArgs":"{\"path\":\"src/a.py\"}"}'  | SDLC_STATE=/tmp/s.json bash scripts/gate-check.sh   # expect a deny message
echo '{"toolName":"create","toolArgs":"{\"path\":\"docs/a.md\"}"}' | SDLC_STATE=/tmp/s.json bash scripts/gate-check.sh   # expect no output
```

- The hook denies writes to `src/` and `tests/` only while Stages 1 to 4 aren't all approved. After that it allows everything.
- If every tool call fails with "hook errored", the CLI treats the error as a denial and can't fix itself. Deactivate the hook from Git Bash, as above.
- A rename shows up in `git status`. Commit it or leave it, and say which in the PR.

---

## 7. Testing and verification

| Layer | How | Where the result is recorded |
|---|---|---|
| Models, storage, PDF, API, template | `python -m pytest -q` (70 tests, temporary folders only) | Terminal output |
| Browser behavior (`app.js`) | Manual, in Chrome or Edge | `docs/verification.md` |
| Timings NFR-12 to NFR-14 | Manual, DevTools Network tab, median of 3 runs | `docs/verification.md` |

There is no automated browser test. Manual checklist:

- Add and remove rows. The 10-row limit holds, and removing the last row leaves one empty row.
- Save shows field errors beside the fields. "Saved" appears on success.
- Reload restores the saved data. Nothing saves by itself.
- Download PDF is disabled until a save, and the PDF shows the last **saved** version.
- Clear Resume: Cancel changes nothing, OK deletes the file and resets the form.
- Ticking "I currently work here" disables and clears the end date. Unticking re-enables it.
- A corrupted data file shows a generic error, refuses Save, and Clear Resume fixes it.

---

## 8. Privacy and storage

- Resume data is PII. It lives only in `data/resume.json` (git-ignored) or the path in `RESUME_FILE`.
- A save writes a temp file in the same folder, then replaces the target with `os.replace`. A crash can't leave a half-written file.
- If the file can't be read, the app shows a generic error, refuses Save, and never overwrites it. Clear Resume deletes it.
- Logs and error responses never contain resume content. Tests use fake data and temporary folders.
- No backups, no encryption, no multi-user access.

---

## 9. Troubleshooting

| Symptom | Fix |
|---|---|
| `chmod: not recognized` | You're in PowerShell. Use Git Bash. |
| `jq: command not found` | `winget install jqlang.jq`, then reopen the terminal. |
| `Denied by preToolUse hook (hook errored)` on every call | See section 6: deactivate the hook from Git Bash, restart the CLI. |
| `Errno 10048` / `winerror 10048` | Port 8000 is in use. Stop the old server or use `--port 8001`. |
| `/stage-N` missing from autocomplete | Run `/skills`, open the Problems tab, and check the folder name matches `name:` in `SKILL.md`. |
| "malformed YAML frontmatter" | The file must start with `---`, with no BOM, CRLF or leftover code fences. `.gitattributes` forces LF. |
| `dns error 11002` in the CLI | A network problem, not a project problem. |
| CRLF warnings on commit | Harmless. `.gitattributes` normalizes them. |

---

## 10. Known issues

- **HITL hook.** `scripts/gate-check.sh` passed its denial test, but the hook errored on tool calls in the Windows CLI during Stage 5 and was disabled for a time. It covers Stages 1 to 4 only.
- **Custom agents.** The CLI reported 7 agents failing to load with a frontmatter error. The stage skills read the agent files by path, so all 8 stages still ran.
- **Skills.** `hitl-gate` and `doc-templates` did not appear in the CLI's installed list, and the Problems tab showed 2 entries.
- **Autocomplete.** `/stage-3`, `/stage-5` and `/stage-7` were missing from the dropdown, though the skills were installed.
- **Python.** Tested on 3.15.2 only. 3.11 is the stated minimum but wasn't tested.
- **PDF and storage.** Basic Latin only. No file locking or concurrent-write protection.

---

## 11. Project documents

| Document | Stage | Purpose |
|---|---|---|
| `.sdlc/input/user-story.md` | Input | The original user story |
| `docs/requirements.md` | 1 | FR-1 to FR-23, NFR-1 to NFR-14, AC-1 to AC-17 |
| `docs/architecture.md` | 2, revised in 3 | Components, data model, endpoints, data flows, PDF rules |
| `docs/design-review.md` | 3 | Findings and the architecture changes they caused |
| `docs/impl-plan.md` | 4 | Tasks T-01 to T-09 with dependencies and coverage |
| `docs/code-review.md` | 6 | Review findings and their resolution |
| `docs/verification.md` | 7 | Test results, browser checks, measured timings |
| `docs/pr-description.md` | 8 | Text for the pull request |

---

## 12. Repository layout

```
resume-builder/
├── .github/
│   ├── copilot-instructions.md   # global rules and the HITL contract
│   ├── agents/                   # 9 role files (8 stages + orchestrator)
│   ├── skills/                   # stage-1..8, hitl-gate, doc-templates, review-checklist
│   ├── instructions/             # rules for src, tests and docs
│   └── hooks/hitl-gate.json      # pre-tool-use gate
├── .sdlc/
│   ├── state.json                # stage status
│   └── input/user-story.md
├── docs/                         # one artifact per stage
├── scripts/                      # gate-check.sh, verify-setup.sh
├── src/resume_builder/
│   ├── main.py  models.py  storage.py  pdf.py
│   ├── templates/index.html
│   └── static/app.js
├── tests/                        # test_models, test_storage, test_pdf, test_api
├── data/                         # created at runtime, git-ignored (PII)
├── requirements.txt
├── pytest.ini
├── README.md
├── .gitattributes                # forces LF line endings
└── .gitignore
```