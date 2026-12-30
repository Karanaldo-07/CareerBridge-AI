# CareerBridge AI

**A local career comparison tool for students and career coaches**

Compare a reviewed résumé with Software Developers, Web Developers, Data Scientists and one pasted vacancy. See which skills earned points, which requirements need evidence, and how one new skill could change the result. Build a weekly practice plan from confirmed gaps.

[Read the production readiness report](PRODUCTION_READINESS_REPORT.md) · [Review the data and credits](DATA_SOURCES.md) · [See the scoring design](REQUIREMENTS.md)

![CareerBridge home screen with upload, paste and synthetic demo options](docs/screenshots/home.png)

## Two-minute demonstration

1. Choose **Try a sample resume**. Expand **Source evidence** and review the extracted facts. Under **Skills you confirm are missing**, add SQL.
2. Enable **Include a job description**. Paste the following fictional vacancy.

   > Develop interactive web interfaces and websites. JavaScript preferred. SQL required.

3. Select **Detect job skills**, mark **SQL** mandatory, and copy `SQL required.` including the period into the clause field. Select **Confirm & compare**.
4. **Your vacancy** shows 50% skill coverage and an unmet SQL requirement. In **Simulate a change**, select SQL to add **35.0 compatibility points**. The actual requirement stays unmet. Reset to restore the baseline.
5. Select **Plan from baseline**. Enter 5 study hours, a goal such as “Join orders and customers in SQL” and 3 hours per week. Generate a plan to see 3 hours in week one and 2 in week two. Open **Evaluation** for historical synthetic metrics. Use **Clear session** before switching people.

| Compare the evidence | Try a skill | Allocate study hours |
| --- | --- | --- |
| [![Vacancy comparison](docs/screenshots/match.png)](docs/screenshots/match.png) | [![SQL simulation](docs/screenshots/simulation.png)](docs/screenshots/simulation.png) | [![Weekly roadmap](docs/screenshots/roadmap.png)](docs/screenshots/roadmap.png) |

[Mobile home](docs/screenshots/mobile.png) · [Profile review](docs/screenshots/review.png) · [Evaluation](docs/screenshots/evaluation.png). These are browser captures of synthetic data.

## Local setup and deployment

Use Git, Python 3.12 and Node.js 24 with npm for the audited Linux setup. The original Windows build used Python 3.10 and Node.js 22.16. Install from the checked-out repository root. Dependency installation needs internet access. The built app runs offline. No API key, environment file, database, model download or hosted service is required.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
Set-Location frontend
npm.cmd ci
npm.cmd run build
Set-Location ..
.\start.cmd
```

### Linux or macOS

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m pip check
(cd frontend && npm ci && npm run build)
.venv/bin/python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open [the local application](http://127.0.0.1:8000/). Stop the process with Ctrl+C. Build before starting FastAPI so it can mount the generated assets. Repeat the build after frontend changes. Restart after backend or catalog changes. If port 8000 is occupied, run the same Uvicorn command with a free port and use that port in the browser. Keep the server bound to loopback. A static host alone cannot run this app.

For a partner demonstration, share the running local window with the synthetic profile. There is no managed public demo. Do not expose the service with a tunnel or public bind. The service assumes a single trusted computer. A network deployment needs separate identity, tenant isolation, resource controls, transport security and privacy review.

### Verification

```bash
.venv/bin/python -m pytest -q
(cd frontend && npm run build && npm audit)
(cd frontend && node smoke.mjs)
```

The browser suite starts and stops its own loopback server and refreshes the seven tracked screenshots. Use a clean checkout with no private evaluation override when generating public captures. Set `CHROME_PATH` to a Chrome, Edge or Chromium executable if auto-detection fails. The optional `PYTHON_PATH` points to the virtual environment's Python executable. Set them in your shell. [.env.example](.env.example) documents these test-only options. The app doesn't load a dotenv file.

For local latency measurements with the app running on port 8000, use `PYTHONPATH=. .venv/bin/python tests/local_latency.py` on Linux. To check the original buildathon report layout, run `node print-draft.mjs` in frontend. Its generated PDF is ignored.

## Architecture and boundaries

| Layer | Responsibility |
| --- | --- |
| React + TypeScript + Vite | Profile correction, selection, what-if state and roadmap UI. The session lives in the open tab. |
| FastAPI | Serves the build and same-origin JSON APIs. GET /skills and /evaluation return vocabulary and an aggregate report. POST /parse accepts UTF-8 text or a PDF. POST /analyze and /plan take JSON. |
| Extraction | pypdf reads text PDFs in a timed worker. A dictionary of 32 skills and aliases creates draft mentions with offsets. Check negation, future plans, education and totals yourself. No OCR. |
| Matching | scikit-learn fits TF-IDF to three bundled O*NET® 31.0 descriptions. Reviewed skill coverage contributes 70 points and word overlap contributes 30. An unavailable component leaves the result unranked. No generative AI or vacancy search. |
| Rules and planning | Reviewed requirements have separate met, unmet and unknown outcomes. Degrees use exact case-insensitive labels. Interpret alternatives manually. Study tasks prioritize mandatory gaps, then potential points per hour. |
| Data | [Catalog](data/onet-31.0.json), [weighted selections](data/role_selections.json) and [historical aggregate](data/synthetic-results.json) are versioned JSON. No accounts or résumé database. |

**Privacy and limits.** Only use trusted text PDFs up to 5 MiB, 10 pages and 50,000 extracted characters, or paste up to 50,000 characters. Avoid names and contact details. Review any proposed facts before comparing. The browser holds the résumé until cleared or replaced. The API processes it in memory. Do not put personal information in logs, screenshots or Git. Offline evaluation is a separate file-based workflow. Keep private labels outside version control. Scores estimate alignment and cannot establish hiring odds or final employer eligibility.

CareerBridge AI originated in SVC AIML Buildathon 2026, Problem Statement 01. See the [development record](DEVELOPMENT_PROGRESS.md) and [contributions](MY_CONTRIBUTION.md). The O*NET® data license applies to the adapted data. Agree software rights and third-party redistribution terms separately before commercial transfer.

### Offline evaluation

**Synthetic benchmark** · Open [the offline worksheet](docs/Label-15.html) locally in a browser. Review all 15 fictional narratives before seeing predictions. Mark demonstrated canonical skills and independently acceptable roles. Save the exported JSON in ignored data/private/. Run the following from the project root after completing the review.

```powershell
.\.venv\Scripts\python.exe -m backend.benchmark data/private/careerbridge-labels.json
```

The command checks the dataset fingerprint, IDs, choices and completeness before scoring. It preserves an existing aggregate. The no-argument command regenerates only the worksheet. Keep the 15 examples fixed and separate from tuning data. Extraction compares predictions with the human skill sets. Ranking uses the same reviewed skills plus the original narrative, so it measures the reviewed-profile workflow. Each method gets credit if its first choice is in the accepted set. Only complete three-role comparisons enter that denominator. Mean and median timings cover ranking only. Synthetic results cannot demonstrate real-world performance.

**Real-world evaluation**

Use consented, de-identified held-out examples. Split by candidate before tuning and label before seeing predictions. In ignored data/private/cases.json create a JSON array with one object per example. Include text (resume string), candidate (reviewed CandidateProfile object), experience_text (reviewed narrative), expected_skills (canonical name array) and acceptable_roles (nonempty occupation code array from DATA_SOURCES.md). Keep tuning examples separate. Never use the demo as evaluation evidence.

Run `.\.venv\Scripts\python.exe -m backend.evaluate data/private/cases.json` from the root. Open Evaluation to read the aggregate data/evaluation.json. Run once per final dataset. Each case gets one timed ranking call after index loading. Agreement compares only complete three-role rankings. Extraction uses all examples. Missing denominators display a dash. Keep private files out of Git.

Preview a synthetic example or supply a local text PDF. Output contains evidence snippets that may be private. Keep it local. For scans, paste the text instead.

```powershell
"Skills: JS, JavaScript, C++" | .\.venv\Scripts\python.exe -m backend.resume
.\.venv\Scripts\python.exe -m backend.resume --pdf "C:\path\to\resume.pdf"
```

Review each suggestion before copying facts into a candidate profile. The parser never calls eligibility. See [Stage 3 scope](REQUIREMENTS.md#stage-3-resume-drafts).

### Try hybrid ranking in PowerShell

This synthetic example uses confirmed skills and a reviewed work summary. Supply only reviewed, contact-free prose. Never pass an entire resume as experience text.

```powershell
@'
from backend.hybrid import default_engine
from backend.schemas import CandidateProfile

candidate = CandidateProfile(technical_skills=["HTML", "CSS", "JS", "Git"])
report = default_engine().rank(candidate, experience_text="Develop interactive web interfaces and websites.")
for item in report["ranked"]:
    print(item["role_title"], round(item["compatibility"], 2), item["overlapping_terms"])
for item in report["unranked"]:
    print(item["role_title"], item["mode"])
'@ | .\.venv\Scripts\python.exe -
```

Inspect `explanations`, `skill_points` and `text_points` on a ranked row. Coverage and cosine similarity use 0–1 scales. Complete results use a 0–100 compatibility index. The index measures alignment and cannot predict hiring. Missing text or skill evidence yields an unranked row with the available signal. For unavailable results, supply confirmed skills and a more descriptive work or project summary.

The local index is cached per process. Restart after catalog changes. The separate Stage 5 `rank_roles` function still provides skill-only ranking. The Stage 6 entry point rejects contradictory skill aliases. Eligibility is independent of both rankings.

Run tests without activating the environment.

```powershell
.\.venv\Scripts\python.exe -m pytest -q tests/test_schemas.py
.\.venv\Scripts\python.exe -m pytest -v tests/test_eligibility.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_resume.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_catalog.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_hybrid.py
.\.venv\Scripts\python.exe -m pytest -q
```

See the [eligibility rules](REQUIREMENTS.md#stage-2-participant-task) for expected outcomes and examples.

- [Design, scope and participant assignments](REQUIREMENTS.md)
- [Data provenance and licensing](DATA_SOURCES.md)
- [Progress and decisions](DEVELOPMENT_PROGRESS.md)
- [My contribution](MY_CONTRIBUTION.md)
- [Submission notes](docs/SUBMISSION_OUTLINE.md)
- [Collaboration rules](AGENTS.md)

Folders are `backend/` for Python, `frontend/` for the browser interface, `tests/` for checks, `data/` for role resources and `docs/` for submission notes.
