# Development progress

## Stage 1 · 2026-12-13 · Design complete

- Inspected an empty F:\Skill_Bridge workspace with no Git repository. Shell reported Python 3.10.1 and Node 22.16.0. Dependency compatibility is untested.
- Created planning files and empty directories. Checked the O*NET database license and proposed a local baseline. No application code, installs, data imports, model downloads or evaluation runs.
- Remaining risks include PDF reading order, limited vocabulary, US occupational bias, unvalidated weights and insufficient independent evaluation labels.

## Decisions for the participant

- Starting roles confirmed in Stage 4. Web Developers replaced the provisional QA role.
- Decide whether true semantic matching is required for the first demo. Default to TF-IDF until a model trial is approved.
- Eligibility logic is confirmed as participant-owned. Review remaining assignments before their stages.

## Stage 2 · 2026-12-14 · Complete

- Windows .venv uses Python 3.10.1, Pydantic 2.14.4 and pytest 9.2.0. pip check passed. Node 22.16.0 and npm 9.8.1 were inspected only.
- Added candidate and career schemas and three synthetic test profiles. The participant implemented the mandatory eligibility engine with AI mentoring and review.
- Full pytest run on 2026-12-14 passed all 28 tests in 0.41 seconds, including 15 schema and 13 eligibility cases.

## Stage 3 · 2026-12-14 · Complete

- Added pypdf 7.3.1, local PDF and text drafts, evidence and skill normalization. Verified the PowerShell text preview and pip check. All 19 parser tests passed.
- Participant restored the per-call checklist before the first condition. Full retest passed all 47 tests in 0.65 seconds on 2026-12-14.
- Exercises 3.5B and 3.6 complete. The participant connected TS review warnings to resume drafts. All 53 tests passed in 0.86 seconds (15 schema, 13 eligibility, 25 parser). A separate check verified deduplication, preservation of other warnings and isolation between drafts. No Stage 4 work started.

## Stage 4 · 2026-12-14 · Complete

- Prepared three O*NET 31.0 drafts and verified a byte-identical rebuild. All 65 tests passed, including 12 catalog checks. No new dependencies.
- The participant finalized all three profiles. Software Developers has six groups totaling 9, Data Scientists has eight totaling 13 and Web Developers has eight totaling 12. Frameworks remain optional.
- Rebuilt the catalog with Angular and Vue.js. Verified identical output on a repeat build, canonical labels and 72 passing tests. No scoring implemented. Stage 5 has not started.

## Stage 5 · 2026-12-14 · Weighted recommendation engine complete

- Exercise 5.1 complete. All five total weight cases and the full 77-test suite passed. Empty roles return zero total weight. Later coverage calculations must handle that denominator as unavailable.
- Exercise 5.2 complete. Seven normalization cases passed, including unknown and empty inputs.
- Exercise 5.3 complete. Eight group matching cases passed. Full suite passed 92 tests.
- Exercise 5.4A complete. Eight matched-weight cases passed and the full suite passed 100 tests.
- Exercise 5.4B complete. All 11 coverage cases and the full 111-test suite passed.
- Exercise 5.5A complete. Six matching evidence cases passed and the full suite passed 117 tests.
- Exercise 5.5B complete. Eight status cases passed and the full suite passed 125 tests.
- Exercise 5.5C complete. Eight explanation checks passed, including totals for all three roles. Full suite passed 133 tests.
- Exercise 5.5D complete. All five role explanation cases and all 138 tests passed.
- Exercise 5.6A Part 1 complete. Six missing-skill normalization cases passed and the full suite passed 144 tests.
- Exercises 5.6A Part 2 and 5.6B complete. The participant corrected the result keys and implemented rank_roles. Unavailable results are excluded, zero retained and ties resolved by ascending role code.
- Exercise 5.7 complete. All 157 tests passed in 1.01 seconds. Python, SQL and Git yielded Software Developers 6/9, Data Scientists 5/13 and Web Developers 3/12. Stage 6 has not started.
- Open review finding: CandidateProfile checks contradictions before alias normalization. Known JS plus missing JavaScript is accepted and earns credit. Resolve contradictory evidence before relying on that result.

## Stage 6 · 2026-12-14 · Local hybrid baseline complete

- Added backend/hybrid.py and scikit-learn 1.7.2. The cached index uses the three role descriptions and reuses participant-authored Stage 5 weights and explanations. The hybrid entry point rejects contradictory aliases. The original Stage 5 function is unchanged.
- Verified pip check, the README preview and the full suite (169 passed, including 12 hybrid cases). The synthetic Git-only case showed how weight choices can outweigh a short text match. Real-world quality and weights still need independent evaluation.
- No embedding model downloaded. No work beyond Stage 6.

## Remaining MVP · 2026-12-15

- Stage 7 · Baseline and temporary scenarios, fixed text, reset and confirmed gaps available. Participant order_gaps pending.
- Stage 8 · Reviewed time estimates, practice goals, verification prompts and roadmap display integrated. Participant schedule_weeks pending. Both assignments are in docs/STAGES_7_8.md.
- Stage 9 · Pasted vacancy skill detection, user-reviewed mandatory clauses, optional targets and independent eligibility checks implemented. Human review is needed to interpret the quoted text.
- Stage 10 · FastAPI serves bounded parsing, analysis, planning, vocabulary, aggregate evaluation and compiled assets. Windows start.cmd uses loopback only.
- Stage 11 · React and TypeScript production build passed. A synthetic Chrome walkthrough exercised the sample, vacancy, simulation, reset, pending planner and evaluation. The home page also fit a 390-pixel viewport.
- Stage 12 · Offline evaluation and dashboard implemented. No consented independent labels supplied. Quality remains unevaluated. The Python suite passed 182 cases and skipped all 13 participant planning cases. FastAPI emitted one OpenTelemetry deprecation warning. pip check found no broken requirements.
- Stage 13 · Draft HTML and seven-page PDF with 12 verified headings and synthetic screenshots. Refresh after reviewing participant work. No submission made.

## Stages 7 and 8 · Final review · 2026-12-15

- Both participant implementations are complete. Ordering validates effort before division, sorts a copy and uses skill ID for ties. Scheduling shares remaining weekly capacity and splits longer tasks without mutating inputs.
- Removed the planning skip helper and tightened the API and browser assertions. All 13 targeted tests and all 195 Python tests passed with zero skips. FastAPI emitted one OpenTelemetry deprecation warning.
- The frontend production build and Chrome walkthrough passed. The synthetic five-hour SQL task received three hours in week one and two in week two. Updated the submission walkthrough and screenshots.
- Independent evaluation still requires consented, de-identified labels. No external submission made.

## Evaluation and submission preparation · 2026-12-15

- Added 15 synthetic narratives and a blank worksheet. The frontend build and Chrome walkthrough passed, including blank-form validation and export using dummy fields. No predictions were generated on the 15 profiles. Human labeling is pending.
- The refreshed seven-page report contains all 12 requested headings, weighs 503,676 bytes and reports no benchmark scores. Regenerate it with measured evidence after labeling.
- The official submission form requires a public GitHub repository. Local packaging does not publish code or submit the project.

## Synthetic benchmark completed · 2026-12-15

- All 15 worksheet entries validated against the frozen profile fingerprint. Participant labels were left unchanged. Of 72 predicted skills, 64 matched the 66 labels. Micro precision was 88.9%, recall 97.0% and F1 92.8%.
- P05 and P08 had no usable text features. Hybrid and skill-only each matched 12 of 13 comparable cases, text-only 9 of 13. Multiple acceptable roles were allowed. P09 was missed by all three. Timing over 15 ranking calls averaged 2.30 ms with median 1.56 ms.
- The benchmark uses reviewed skills and synthetic narratives. Some explicit mentions were omitted from labels, and extraction included planned or negated skills. No real-world performance claim is supported.
- Production build and browser walkthrough passed. Updated the report and dashboard with measured results. The source package uses data/synthetic-results.json when no local evaluation overrides it. Raw labels remain outside the repository.

## Product audit · 2026-12-30

- Reproduced the clean 195-test baseline. Validated the two original O*NET® 31.0 CSVs and rebuilt the same catalog in memory. The Stage 5 alias conflict now fails in the candidate schema before scoring.
- Updated the local API, document worker, profile review, eligibility explanations and browser recovery. Removed the obsolete Stage 7 and 8 pending branches while retaining the existing plan response shape.
- The revised suite passed 222 Python tests and the expanded Chromium walkthrough. The production bundle, synthetic captures and print layout were rebuilt on Linux. See [the audit report](PRODUCTION_READINESS_REPORT.md) for limitations and commercial review. The historical participant evaluation remains unchanged.

## Commercial demonstration update, 30 December 2026

The owner commissioned Codex to implement the product expansion following the audit. Codex added 18 coaching specializations, extraction and review changes, a synthetic CPU comparison, the separate static walkthrough, presentation materials, UI, tests and release automation. The original participant's eligibility, coverage, priority and scheduling algorithms remain in use. New weights and benchmark labels are AI-authored examples. No new participant authorship, employer validation, external submission or rights transfer is claimed. Earlier stage notes describe the historical build. See PRODUCTION_READINESS_REPORT.md for current scope.
