# Resume Builder: an Agentic SDLC Demo

A small, local web app that lets one user fill in a resume form, save it, and download an A4 PDF. It was built with an **agentic SDLC pipeline** driven by GitHub Copilot, with a **human approval gate (HITL)** at every one of 8 stages.

- **Stack:** Python 3.11+, FastAPI, Pydantic, Jinja, vanilla JavaScript, ReportLab
- **Scope:** two features (form with save, PDF download), single user, runs on `127.0.0.1` only, no login
- **Status:** all 8 SDLC stages approved, 70 automated tests

---

## 1. Quick start (run the app)

```bash
git clone https://github.com/sagar904989/resume-builder-with-github-copilot.git
cd resume-builder-with-github-copilot
python -m venv .venv
source .venv/Scripts/activate        # Git Bash on Windows
# source .venv/bin/activate          # macOS / Linux
pip install -r requirements.txt
python -m uvicorn --app-dir src resume_builder.main:app --host 127.0.0.1 --port 8000
```

Open <http://127.0.0.1:8000>.

| Task | Command |
|---|---|
| Run tests | `python -m pytest -q` |
| Change the data file | `export RESUME_FILE=/tmp/resume.json` before starting |
| Default data file | `./data/resume.json` (git-ignored, contains PII) |
| Use another port | change `--port 8000` |

If port 8000 is busy, you'll see `[winerror 10048]`. Use another port, or stop the old process.

---

## 2. What the app does

| Feature | Behavior |
|---|---|
| Resume form | Personal info, summary, skills, work experience, education. Add/remove rows (max 10 each). |
| Save | Validates on the server, then saves one resume to a local JSON file with an atomic replace. |
| Restore | Saved data reloads after a page refresh or app restart. |
| Clear Resume | Confirm dialog, then deletes the saved file (even an unreadable one) and resets the form. |
| Download PDF | A4, selectable text, fixed layout, last **saved** resume only. Disabled when nothing is saved. |

Out of scope: templates, AI, accounts, DOCX, Letter size, non-Latin text, cloud, and more. See `docs/requirements.md`.

---

## 3. The agentic workflow

### 3.1 The 8 stages

```mermaid
flowchart LR
    US[".sdlc/input/user-story.md"] --> S1
    S1["1 Requirements"] -->|APPROVE| S2["2 Architecture"]
    S2 -->|APPROVE| S3["3 Design review"]
    S3 -->|APPROVE| S4["4 Implementation plan"]
    S4 -->|APPROVE| S5["5 Implementation"]
    S5 -->|APPROVE| S6["6 Code review"]
    S6 -->|APPROVE| S7["7 Verification"]
    S7 -->|APPROVE| S8["8 PR description"]
    S8 -->|APPROVE| PR(["Human opens the PR"])

    classDef gate fill:#fff3cd,stroke:#b58900;
    class S1,S2,S3,S4,S5,S6,S7,S8 gate;
```

Every box ends in a human decision. Copilot never moves to the next stage on its own.

| # | Stage | Command | Output |
|---|---|---|---|
| 1 | Requirements | `/stage-1-requirements` | `docs/requirements.md` |
| 2 | Architecture | `/stage-2-architecture` | `docs/architecture.md` |
| 3 | Design review | `/stage-3-design-review` | `docs/design-review.md` (+ architecture edits) |
| 4 | Implementation plan | `/stage-4-impl-plan` | `docs/impl-plan.md` |
| 5 | Implementation | `/stage-5-implementation` | `src/`, `tests/` (one task at a time) |
| 6 | Code review | `/stage-6-code-review` | `docs/code-review.md` |
| 7 | Verification | `/stage-7-verify` | `docs/verification.md` |
| 8 | PR | `/stage-8-pr` | `docs/pr-description.md` |

`/sdlc-orchestrator` (optional skill) shows the status table and runs only the next pending stage.

### 3.2 The HITL loop (same for every stage)

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> in_review: Copilot drafts the artifact
    in_review --> approved: human replies APPROVE
    in_review --> in_review: human replies REVISE: feedback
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
    C->>H: clarifying questions (stages 1, 2)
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

### 3.3 The building blocks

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
| `agents/*.agent.md` | The role and process for each stage (BA, architect, reviewer, and so on). |
| `skills/hitl-gate`, `doc-templates`, `review-checklist` | Shared approval protocol, document templates and review checklist. |
| `instructions/*.md` | Path-scoped rules for `src/`, `tests/` and `docs/`. |
| `.sdlc/state.json` | The single source of truth for stage status. |
| `hooks/hitl-gate.json` + `scripts/gate-check.sh` | A pre-tool-use hook that denies writes to `src/` and `tests/` until Stages 1 to 4 are approved. |

**The gate has limits.** It checks Stages 1 to 4 only, and it can't see writes made through the shell tool. In Stage 5 and later, your own check after each task is the real control.

### 3.4 Stage 5 task loop and plan

```mermaid
flowchart LR
    T1["T-01 HITL gate"] --> T2["T-02 project setup"]
    T2 --> T3["T-03 models"]
    T2 --> T9
    T3 --> T4["T-04 storage"]
    T3 --> T5["T-05 PDF"]
    T3 --> T6
    T4 --> T6["T-06 API routes"]
    T5 --> T6
    T6 --> T7["T-07 form template"]
    T7 --> T8["T-08 app.js"]
    T6 --> T9["T-09 README"]
    T8 --> T9
```

```mermaid
flowchart TD
    A["/stage-5-implementation"] --> B["Copilot picks the next unfinished task"]
    B --> C["Writes code and tests, runs pytest"]
    C --> D["Marks task in_review and STOPS"]
    D --> E{"Human checks<br/>git status, git diff, pytest"}
    E -->|APPROVE| F["git commit by name, task is done"]
    E -->|REVISE| C
    F -->|more tasks| A
    F -->|all done| G["Stage 5 in_review, final APPROVE"]
```

---

## 4. How the app works

```mermaid
flowchart LR
    Browser["Chrome / Edge"] -->|GET /| Page["Jinja form page"]
    Browser -->|POST, DELETE, GET| API["FastAPI<br/>main.py"]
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
| `src/resume_builder/templates/index.html` | The form. Saved data is embedded with `|tojson`. |
| `src/resume_builder/static/app.js` | Add/remove rows, field errors, Clear Resume, current-role behavior |

| Endpoint | Success | Errors |
|---|---|---|
| `GET /` | 200 HTML | |
| `GET /api/resume` | 200 | 500 unreadable file |
| `POST /api/resume` | 200 "Saved" | 422 field errors, 409 unreadable file, 500 write failure |
| `DELETE /api/resume` | 204 | 500 |
| `GET /api/resume/pdf` | 200 `resume.pdf` | 404 "Save your resume first", 409 unreadable, 500 |

Validation errors return `{"errors":[{"field":"...","message":"..."}]}` and never repeat what the user typed.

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
git clone <repo-url> && cd resume-builder
python -m venv .venv && source .venv/Scripts/activate
pip install -r requirements.txt
python -m pytest -q                    # expect 70 passed
bash scripts/verify-setup.sh | tail    # checks agents, skills, state.json
jq -r '.stages | to_entries[] | "Stage \(.key) \(.value.status)"' .sdlc/state.json
```

### 5.3 Read in this order

1. `.sdlc/input/user-story.md`: the original story
2. `docs/requirements.md`: FR, NFR and acceptance criteria
3. `docs/architecture.md`: design and data-flow diagrams
4. `docs/design-review.md`: findings and decisions
5. `docs/impl-plan.md`: tasks T-01 to T-09
6. `docs/code-review.md`, `docs/verification.md`, `docs/pr-description.md`

### 5.4 Run a change through the pipeline

1. **Start from the state.** Run `jq . .sdlc/state.json`, or the `/sdlc-orchestrator` skill.
2. **Reopen or start a stage.** To change a requirement, run `/stage-1-requirements` and answer the questions. For a new feature, update the user story first.
3. **Read the artifact before you approve.** Don't approve a summary. Open the file.
4. **Reply** `APPROVE`, `REVISE: <what is wrong>` or `REJECT`.
5. **Check what changed:**
   ```bash
   git diff .sdlc/state.json   # exactly one stage flips, current_stage +1, next stage stays pending
   git status --short
   ```
6. **Commit by name.** Don't use `git add .`.
   ```bash
   git add docs/requirements.md .sdlc/state.json
   git commit -m "docs(stage-1): requirements approved"
   ```
7. **Repeat for Stages 2 to 4**, then Stage 5 one task at a time.
8. **After every Stage 5 task:**
   ```bash
   git status --short src tests    # only that task's files
   python -m pytest -q
   ```
9. **Stages 6 and 7:** do the browser checks yourself and record real timings in `docs/verification.md`. Never let the agent mark a check as passed from reading the code.
10. **Stage 8:** Copilot drafts the PR text. You push the branch and open the PR on GitHub.

### 5.5 Rules to follow

- Never approve from a summary alone. Read the file.
- Approve only after the diffs and tests are checked. Copilot wrote both the code and the tests.
- Don't edit `state.json` by hand, unless you fix a drifted state. Commit that fix on its own.
- Use fake data only (`Test User`, `test@example.com`). Resume data is PII.
- Don't commit `.env`, `data/` or `.venv/`.
- Keep the scope small. Don't add anything listed under Out of Scope in `docs/requirements.md`.

---

## 6. Testing

| Layer | How |
|---|---|
| Models, storage, PDF, API, template | `python -m pytest -q` (70 tests, temp directories only) |
| Browser behavior (`app.js`) | **Manual**, in Chrome or Edge. No automated browser test exists. |
| Performance (NFR-12 to NFR-14) | **Manual**, in DevTools. Results are in `docs/verification.md`. |

Manual checklist: add and remove rows, the 10-row limit, Save errors beside fields, Saved message, reload restores data, Download PDF disabled until saved, PDF shows the last saved version, Clear Resume Cancel and OK, nothing autosaves.

---

## 7. Troubleshooting

| Symptom | Fix |
|---|---|
| `chmod: not recognized` | You're in PowerShell. Use Git Bash. |
| `jq: command not found` | `winget install jqlang.jq`, then reopen the terminal. |
| `Denied by preToolUse hook (hook errored)` on every call | The hook fails on Windows. In Git Bash: `mv .github/hooks/hitl-gate.json .github/hooks/hitl-gate.json.disabled`, restart the CLI, and fix the hook. |
| `Errno 10048` | Port 8000 is in use. Stop the old server or use `--port 8001`. |
| `/stage-N` missing from autocomplete | Run `/skills` and read the Problems tab. Check the folder name matches `name:` in `SKILL.md`. |
| Skill or agent "malformed YAML frontmatter" | The file must start with `---` and have no BOM, CRLF or leftover code fences. `.gitattributes` forces LF. |
| `dns error 11002` in the CLI | A network problem, not a project problem. |
| CRLF warnings on commit | Harmless. `.gitattributes` normalizes them. |

---

## 8. Known issues

- **HITL hook.** `scripts/gate-check.sh` passed its denial test, but the hook errored on tool calls in the Windows CLI during Stage 5 and was renamed temporarily. It only covers Stages 1 to 4.
- **Custom agents.** The Copilot CLI reported 7 agents failing to load with a frontmatter error. The stage skills read the agent files by path, so all 8 stages still ran.
- **Skills.** `hitl-gate` and `doc-templates` didn't show in the CLI's installed list, and the Problems tab showed 2 entries.
- **Autocomplete.** `/stage-3`, `/stage-5` and `/stage-7` were missing from the dropdown, though the skills were installed.
- **Python.** Tested on 3.15.2 only. 3.11 is the stated minimum but wasn't tested.
- **PDF.** Basic Latin only. There is no file locking and no concurrent-write protection.

---
## 6. Project documents

| Document | Stage | Purpose |
|---|---|---|
| `.sdlc/input/user-story.md` | Input | The original user story |
| `docs/requirements.md` | 1 | FR-1 to FR-23, NFR-1 to NFR-14, AC-1 to AC-17 |
| `docs/architecture.md` | 2, revised in 3 | Components, data model, endpoints, data flows, PDF rules |
| `docs/design-review.md` | 3 | Review findings and the architecture changes they caused |
| `docs/impl-plan.md` | 4 | Tasks T-01 to T-09 with dependencies and coverage |
| `docs/code-review.md` | 6 | Review findings CR-1 to CR-3 and their resolution |
| `docs/verification.md` | 7 | Test results, browser checks and measured timings |
| `docs/pr-description.md` | 8 | Text for the pull request |

## 7. End-to-end flow: requirement to pull request

```mermaid
flowchart TD
    A["User story<br/>.sdlc/input/user-story.md"] --> B["Stage 1: Requirements<br/>docs/requirements.md"]
    B -->|human APPROVE + commit| C["Stage 2: Architecture<br/>docs/architecture.md"]
    C -->|human APPROVE + commit| D["Stage 3: Design review<br/>docs/design-review.md"]
    D -->|human APPROVE + commit| E["Stage 4: Implementation plan<br/>docs/impl-plan.md"]
    E -->|human APPROVE + commit| F["Stage 5: one task at a time"]
    F --> F1["Implement task T-0N<br/>src/ and tests/"]
    F1 --> F2["Human checks:<br/>git status, pytest"]
    F2 -->|APPROVE, commit by name| F
    F2 -->|REVISE| F1
    F -->|all tasks done| G["Stage 5 approved"]
    G --> H["Stage 6: Code review<br/>docs/code-review.md"]
    H -->|fixes applied and approved| I["Stage 7: Verification<br/>docs/verification.md"]
    I -->|manual browser checks<br/>and timings recorded| J["Stage 8: PR description<br/>docs/pr-description.md"]
    J -->|human approves| K["Human pushes feature branch<br/>and opens PR to main"]
    K --> L["Review, then merge"]
```

Copilot never pushes, opens or merges a PR. Each stage waits for a human decision.

## 8. Testing and manual verification

| Layer | How it's checked | Where the result is recorded |
|---|---|---|
| Models, storage, PDF, API, template | `python -m pytest -q` (70 tests, temporary folders only) | Terminal output |
| Browser behavior in `app.js` | Manual, in Chrome or Edge | `docs/verification.md` |
| Timings: NFR-12 to NFR-14 | Manual, in DevTools Network tab, median of 3 runs | `docs/verification.md` |

Manual browser checklist:
- Add and remove rows. Removing the last row leaves one empty row.
- Save shows field errors next to the fields, and the Saved message appears on success.
- Reload restores the saved data.
- Download PDF is disabled until a save, and the PDF shows the last saved version.
- Clear Resume: Cancel changes nothing, OK deletes the file and resets the form.
- The current-role box disables and clears the end date.
- Nothing saves automatically.

## 9. Privacy and storage

- Resume data is personal data (PII). It's stored only in `data/resume.json` (git-ignored) or in the path set by `RESUME_FILE`.
- Saves replace the file in one step, using a temp file and `os.replace`, so a crash can't leave a half-written file.
- If the file can't be read, the app shows a generic error, refuses to save, and doesn't overwrite it. Clear Resume deletes it.
- Logs and error responses never include resume content. Tests use only fake data such as `Test User` and `test@example.com`.
- Don't commit `.env`, `data/` or `.venv/`.

## 9. Repository layout

```
resume-builder/
├── .github/
│   ├── copilot-instructions.md   # global rules and the HITL contract
│   ├── agents/                   # 9 role files, one per stage plus the orchestrator
│   ├── skills/                   # /stage-1..8, hitl-gate, doc-templates, review-checklist
│   ├── instructions/             # rules for src, tests and docs
│   └── hooks/hitl-gate.json      # pre-tool-use gate
├── .sdlc/
│   ├── state.json                # stage status
│   └── input/user-story.md
├── docs/                         # one artifact per stage
├── scripts/                      # gate-check.sh, verify-setup.sh
├── src/resume_builder/           # the application
├── tests/                        # pytest suite
├── requirements.txt
└── pytest.ini
```