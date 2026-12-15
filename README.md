# CareerBridge AI
**Explainable Career Intelligence and Skill Gap Simulator**

SVC AIML Buildathon 2026 · Problem Statement 01 · AI-Powered Education & Career Intelligence Platform

A student should be able to ask “Which roles match my experience, what requirements still need evidence, and what changes if I learn one skill?”

The local app takes a text PDF or pasted resume, lets the student correct extracted facts, compares roles, and previews how a skill changes compatibility. A pasted vacancy can add explicit eligibility checks.

Hybrid ranking combines weighted skill coverage with TF-IDF text similarity for three [occupation profiles](data/onet-31.0.json). See [participant selections](data/role_selections.json) and [data credits](DATA_SOURCES.md).

**Run the prepared app** with `.\start.cmd` from the project root. Open http://127.0.0.1:8000 and choose **Try a sample resume**. Clear the session after use. Stop with Ctrl+C. Keep the service on loopback.

**Learning roadmap** · Confirm missing skills, choose one option per alternative group and enter study goals, effort estimates and a weekly budget. The [planner](docs/STAGES_7_8.md) prioritizes mandatory gaps and schedules practice across weeks. Open Evaluation for the [measured synthetic results](data/synthetic-results.json). The packaged snapshot appears when there is no local data/evaluation.json override. Only aggregate results are bundled.

### Local setup

From the repository root in PowerShell, create the environment only if missing. Run the install command when dependencies change.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Set-Location frontend
npm.cmd ci
npm.cmd run build
Set-Location ..
.\start.cmd
```

Use Python 3.10 and Node 22.16 as tested. Rebuild the frontend after UI edits. Restart the server after Python edits. The build runs offline after installation. For a synthetic browser check with local Chrome or Edge run `node smoke.mjs` from frontend after building. This refreshes the synthetic screenshots in docs/screenshots. Review the editable docs/submission.html before using `node print-draft.mjs` there to regenerate the submission PDF.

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
