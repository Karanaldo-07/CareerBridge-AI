# CareerBridge AI engineering plan

## MVP and acceptance

Target one student on a Windows CPU laptop. The demo is complete when the student can perform the following offline after setup.

1. Load a text PDF or paste text. Review detected skills, education and experience with supporting snippets. Correct mistakes and enter missing facts. For unreadable or scanned PDFs offer paste mode.
2. Compare three reviewed technology roles. Open a breakdown of weighted matches, text overlap, missing evidence and eligibility.
3. Paste one job description (JD), review detected skills and confirm mandatory clauses. Reuse the same scoring and rule services for the job.
4. Toggle a hypothetical skill, see the score change, reset, then generate a priority-ordered roadmap within a weekly time budget.
5. Inspect a small evaluation view showing measured results with sample counts and limitations, or “Not evaluated” when evidence is unavailable.

**Essential** — the above flow, explainable scoring, privacy, source credits and unit tests. Treat absent mentions as unconfirmed skills. Allow review before recommending.

**Optional** — interview practice, OCR, additional languages and occupations, saved history, charts, course integrations and a semantic model upgrade. No user accounts or model training needed.

## Architecture

Use a single FastAPI process with plain Python functions for parsing, normalization, ranking, rules and planning. Keep reviewed role definitions in versioned JSON and request data in memory. A small React + TypeScript + Vite client owns the editable profile and scenario state. Use plain CSS and tables initially. Serve built assets from FastAPI for the demo.

A Streamlit prototype would reduce setup, but the React client gives direct control over side-by-side edits and reset. Defer SQLite until persistence is needed. Start with pypdf for text PDFs and compare PyMuPDF only if extraction quality warrants a dependency and license review. Use scikit-learn for the baseline and Pytest for tests. Verify Windows package compatibility before pinning.

Implemented local flow

- POST `/parse` accepts bounded PDF or text input and returns a draft profile. Validate file type, size and page count. Avoid storing files or logging request bodies.
- POST `/analyze` accepts a confirmed profile, optional JD and rules and hypothetical skill IDs. Return baseline and scenario results together. No database writes.
- GET `/skills` returns canonical choices. POST `/plan` accepts the weekly budget and reviewed tasks separately so changes to effort estimates do not rerun ranking. See [Stage 7 and 8 contracts](docs/STAGES_7_8.md).
- Review vacancy skills as individual equally weighted targets. Only explicit user selections create mandatory rules. A matching verbatim excerpt is required. Human review determines whether it supports the rules. Do not mark alternatives as individually mandatory.
- GET `/evaluation` reads aggregate results from an offline evaluation run. Keep individual documents out of the response.

## Stage 3 resume drafts

Use `backend.resume.parse_text(str)` or `parse_pdf(bytes)` locally. Both return a separate `ResumeDraft` with in-memory text, skill mentions and original character offsets, suggested degrees, explicit experience totals and graduation years. Missing or conflicting scalar values stay unknown. Review evidence before creating a confirmed profile. Never infer confirmed missing skills from silence.

Initial limits are 5 MiB, 10 pages and 50,000 extracted characters. These are input limits, not a sandbox for untrusted files. Use local trusted documents. Encrypted or textless PDFs need pasted text. No OCR, date arithmetic, proficiency inference, internship aggregation or automatic eligibility. The CLI omits the full text but may show personal details in evidence lines.

The provisional vocabulary in `backend/skills.py` is project-authored. For resume text, accept TypeScript spelled out, TS in explicit skill lists and TS in a development context such as using TS and Angular. Flag ambiguous TS training for manual review via a TS warning. Ignore employee IDs such as TS-2026. Review and ignore must not add TypeScript to suggested skills or accepted mentions for that occurrence. See the six participant decisions in `tests/test_resume.py`.

## Stage 4 role review

Load the three source profiles with `backend.catalog.load_profiles()`. Each occupation has an O*NET-SOC code, title, description, mapped skill evidence and unmatched source terms. A skill association is a candidate for review. Never infer a degree, experience minimum or mandatory skill from it.

The participant selects skills for a student-facing version of each role in `data/role_selections.json`. Each entry needs an exact canonical `skill`, integer `weight` (2 core or 1 supporting) and a nonempty `rationale` connecting the skill to a role task. A useful test is whether a different tool could perform the same task. Avoid making every alternative a separate core expectation. Empty lists indicate pending review. Validate one occupation at a time and check that the draft is representative before accepting it. Weights are project judgments, independent of source labels.

An optional `alternatives` list adds equivalent options to a decision. All options must have source evidence and appear only once per role. Count the weight once if any option matches, even if multiple options match. Use `RoleProfile.selections` for future weighting. The flat `as_career().optional_skills` list preserves names only and sets no eligibility requirements.

## Matching

Stage 5 implements the skill-only K component in `backend/recommendation.py`. Use `build_role_recommendation` for a single profile, including when coverage is unavailable. `rank_roles` sorts available results by descending unrounded K then ascending occupation code. Zero coverage remains rankable. Each group is missing only if every option is explicitly absent. Other unmatched groups are unconfirmed.

Stage 6 uses `backend.hybrid.default_engine().rank(candidate, experience_text=...)`. Fit English word unigrams on the three O*NET 31.0 descriptions once per index. Transform reviewed project titles, project descriptions and optional experience prose. No task table, skill lists, contact fields or candidate data enter fitting. Common email, URL and phone patterns are stripped as a precaution. Input still requires review. If aliases conflict across positive and negative evidence, resolve them before ranking.

The result separates `ranked` hybrid rows from `unranked` rows labeled `skills_only`, `text_only` or `unavailable`. A zero cosine between two nonempty vectors is valid. An empty vector means unavailable. Partial rows expose raw signals and null compatibility and point contributions. Overlapping terms are ordered by descending TF-IDF product and then alphabetically.

Normalize case and whitespace. Match longest reviewed aliases with punctuation-aware boundaries, preserve C++ and C#, and deduplicate canonical IDs. Keep original spans for review. A mention alone cannot prove proficiency.

For each role define unique skill IDs with positive weights. Start with 2 for a reviewed core skill and 1 for supporting skills. Record the reasoning. Use equal weights for JD skills unless reviewed. These are design choices, independent of mandatory rules.

- **K** = sum of weights of confirmed matching skills / sum of all target skill weights.
- **T** = cosine similarity of TF-IDF vectors for reviewed project/experience text and the target description. Fit once on a fixed version of role descriptions and task text if available. Transform candidates and JDs without refitting. Exclude contact details. TF-IDF measures lexical overlap and can miss synonyms.
- **Compatibility** = 100 × (0.70 K + 0.30 T). Round only for display. Report both contributions, matched IDs, missing IDs and overlapping terms. Rank by unrounded score then stable role ID. This index estimates alignment, never hiring odds.
- If either text vector is zero, show skill coverage only. If no target skills exist, show text overlap only if available. Label partial results and exclude them from full-score ranking. Ask for more input if neither signal exists.
- **Semantic upgrade** — with approval, compare CPU all-MiniLM-L6-v2 sentence embeddings against TF-IDF on the same cases. Replace T with cosine clipped to [0,1] only if ranking quality and latency justify it. Cache role vectors, record the model version and label each scoring mode. The baseline alone does not deliver semantic matching.

## Eligibility

Only explicit, confirmed mandatory clauses become rules. Keep the source excerpt, field, operator, threshold and unit. Preferences affect matching only. Never infer a degree cutoff from an occupation. Route ambiguous equivalences or complex alternatives to manual review.

Evaluate each rule against confirmed facts. Return met, unmet or unknown with actual and required values. For an AND group, any unmet rule takes precedence, otherwise any unknown requires review, otherwise all are met. Empty rules mean “No confirmed requirements”. Never suppress a failed rule because of high similarity. Keep all roles visible with separate badges. A missing resume mention is unknown unless the student confirms absence.

## Simulator and roadmap

Keep an immutable baseline. Add temporary canonical skill IDs to a copy, rerun coverage across the same roles and hold text similarity fixed. Display before, after, point delta and remaining gaps. Keep actual eligibility unchanged and label any simulated skill-rule effect separately. Never imply a new credential. Reset must reproduce the original analysis.

For a missing skill of weight w and total target weight W, full-score gain is 70 × w/W points. Prioritize confirmed unmet mandatory skills first, then gain per estimated study hour, then stable ID. Show unknown requirements as verification tasks. Separate non-skill barriers. Use reviewed positive effort estimates and split tasks over weeks without exceeding the entered positive budget. Flag missing estimates for review. Include a practice deliverable for each skill. Time estimates cannot guarantee mastery.

## Evaluation plan

Collect consented, de-identified examples. Have a human mark expected skill IDs and acceptable roles before seeing predictions. Separate tuning and held-out examples by candidate. Compare skill-only, text-only and hybrid rankings using top-1 agreement on the three roles. Report skill extraction micro precision, recall and F1, rule-test outcomes and median CPU latency with hardware, run count, version and sample size. Mark undefined metrics unavailable. Keep unit fixtures separate from real evaluation evidence.

## Ownership

| Owner | Work |
| --- | --- |
| Participant | Implement eligibility, weighted coverage and gap ordering, and the weekly scheduling algorithm. Justify weights and independently label evaluation cases. |
| AI-assisted | Architecture notes, setup scaffolding when requested, parsing and API plumbing, UI shell, code review and test suggestions. |
| Collaborative | Select occupations, review aliases and sources, design simulator interactions, compare ranking methods, interpret errors and assemble evidence. |

### Stage 2 participant task

Stage 2 assigns the scaffold and initial acceptance tests to AI assistance. The participant owns the full rule logic. Replace the placeholder inside `backend/eligibility.py` only.

```python
def check_eligibility(candidate: CandidateProfile, career: CareerProfile) -> EligibilityResult:
```

Inputs are validated objects from `backend/schemas.py`. Return an overall `status` and a list of `RuleCheck(rule, outcome, reason)` objects using keyword arguments. Each reason should explain what was required and what was confirmed or unknown. Keep all checks even after a failure. Do not mutate either input.

Think of a checklist where each mandatory item can be answered yes, no or unknown. A confirmed no settles the overall result, but keep checking so the student sees every gap. Ignore optional skills and compatibility entirely.

**Pseudocode**

```text
Start an empty checklist.
For each distinct mandatory skill, compare its case-folded name with
    technical_skills and confirmed_missing_skills.
    Present means met. Explicitly absent means unmet. Otherwise unknown.
If the career specifies a minimum, compare confirmed months with it.
    Unknown months stay unknown. Equality meets the minimum.
If the career lists accepted qualifications, check for any shared qualification.
    Unknown education stays unknown. A reviewed list with no match is unmet.
Summarize the complete checklist using the table below.
```

Use rule IDs `skill:<casefolded name>`, `experience` and `education`. Compare qualifications without case sensitivity. Keep punctuation. Only use reviewed education lists, where [] confirms no qualifications. Leave partial or ambiguous education as None. A skill omitted from a resume stays unknown. Never add internships or project durations to confirmed experience automatically.

| Checklist condition in priority order | Overall status |
| --- | --- |
| No confirmed rules | `no_confirmed_requirements` |
| Any confirmed failure | `ineligible` |
| No failure and at least one unknown | `insufficient_information` |
| Every confirmed rule met | `eligible` |

Run `.\.venv\Scripts\python.exe -m pytest -v tests/test_eligibility.py` in PowerShell from the project root. Begin with the fresher case by appending `-k fresher`. All 13 cases should pass when complete. Review explanations manually for specificity. The schema suite handles invalid month inputs.

| Actual months | Minimum | Expected |
| --- | --- | --- |
| 12 | 12 | Met |
| 13 | 12 | Met |
| 11 | 12 | Unmet |
| 0 | 0 | Met |
| Missing | 12 | Unknown |
| 0 | Missing | No confirmed requirements |
| -1, true or 1.5 | 12 | Validation error |
| 12 | -1 | Validation error |

Acceptance requires passing each case, deterministic explanations and no dependency on a resume parser or score. Explain why missing experience differs from zero during review. These are boundary tests, not collected candidate records.
