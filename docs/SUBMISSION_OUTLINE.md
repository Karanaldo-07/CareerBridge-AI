# CareerBridge AI submission notes

The [editable report](submission.html) produces CareerBridge-Submission.pdf, seven pages under 10 MB with all twelve headings. The [official form](https://www.svctechai.com/buildathon.html) requires a public GitHub link and one PDF or DOCX. The source ZIP is for repository preparation. Confirm originality and team details personally. No submission has been made.

## 01. Project Overview

CareerBridge AI aims to help students and fresh graduates compare careers and plan what to learn next.

## 02. Problem Statement

Problem Statement 01 — AI-Powered Education & Career Intelligence Platform. Students need to distinguish skill gaps from mandatory entry criteria.

## 03. Proposed Solution

Review resume evidence, compare roles and a pasted vacancy, simulate new skills and plan weekly study.

## 04. System Architecture

React sends inputs to FastAPI, displays the extracted evidence for correction and submits a reviewed profile. Python reads a versioned catalog, scores a baseline and a temporary copy and checks only real evidence against confirmed rules. The draft includes a flow diagram.

## 05. Technologies and Tools Used

Stage 6 runs scikit-learn 1.7.2 locally on CPU. No external inference API or downloaded embedding model is used.

Stage 3 uses pypdf 7.3.1 for local PDF extraction and Python regular expressions for field and skill suggestions.

Stage 2 validation ran in a Windows virtual environment with Python 3.10.1, Pydantic 2.14.4 and pytest 9.2.0. Node 22.16.0 and npm build the React TypeScript client through Vite. Uvicorn serves FastAPI on loopback.

## 06. Implementation Methodology

Codex added the simulator, vacancy comparison, roadmap inputs, planning contracts, API, browser client and offline evaluation tooling. The participant implemented priority ordering and weekly scheduling. All 195 Python tests passed with zero skips, including 13 planning cases.

For Web Developers, the participant selected HTML, CSS, JavaScript and Git as core skills. React, Angular and Vue.js share one supporting weight for user interface development. Node.js and Django share another for backend logic. TypeScript and SQL each carry one supporting weight.

The participant selected five core skills for Data Scientists covering programming, queries, data cleaning, numerical computation and machine learning. Git, reporting and deep learning each carry one supporting weight. Power BI and Excel are alternatives for reporting. TensorFlow and PyTorch are alternatives for optional deep learning experience.

The participant defined six Software Developers skill groups. Python or Java share one application development weight. PostgreSQL or MySQL share one practical database weight. SQL separately represents query skills. These choices describe a project profile and impose no employer eligibility rules.

Stage 3 returns a review draft with source spans for skill mentions and lines for suggested qualifications, explicit experience totals and graduation years. The participant added context checks for TS and a clarification warning for ambiguous mentions. No extracted value automatically enters the eligibility engine. All 25 parser tests used synthetic inputs, including in-memory PDFs.

The participant implemented separate checks for mandatory skills, experience and education. A confirmed failure takes priority over unknown evidence. Each result retains the individual explanations. All 15 schema tests and 13 eligibility tests passed on 2026-12-14. These tests verify software behavior. The synthetic benchmark is reported below. See the [contribution record](../MY_CONTRIBUTION.md).

## 07. AI/ML Model Details

Stage 5 calculates K by dividing matched group weights by total available weight. Core groups carry two points and supporting groups one. Alternatives share a weight. Explanations distinguish matched, missing and unconfirmed groups. Eligibility remains separate.

Stage 6 fits a TF-IDF vocabulary on three O*NET occupation descriptions using English stop-word removal and L2 normalization. T measures cosine similarity to reviewed project and experience text. Complete results combine 70K and 30T points. The engine reports both contributions and shared terms, ranks by unrounded total and breaks ties by occupation code. Incomplete results appear separately. These weights are design choices. The 169 passing software tests do not establish recommendation accuracy or hiring probability.

## 08. Dataset Information

The [15 synthetic profiles](../data/synthetic-15.json) are separate from unit fixtures and real-world evidence. Use the [blind worksheet](Label-15.html) before evaluating. The participant supplied labels for all 15. Micro extraction precision was 88.9%, recall 97.0% and F1 92.8%. The hybrid and skill-only methods each matched 12 of 13 comparable profiles, versus 9 of 13 for text alone. P05 and P08 had no usable text features. All methods missed P09. Mean ranking time was 2.30 ms and median 1.56 ms. See [measured results](../data/synthetic-results.json).

The participant selected Software Developers, Data Scientists and Web Developers. Stage 4 joined 768 software examples for these occupations from the O*NET® 31.0 Database. Across the three roles, 67 examples mapped to the current vocabulary and 701 remain unmatched. Counts include shared skills across roles. The US source does not define local hiring requirements. Include the [attribution, license, transformations and source counts](../DATA_SOURCES.md) in the final submission. Synthetic profiles and parser examples support testing only.

## 09. API Integrations

POST /parse accepts text or PDF, POST /analyze compares reviewed profiles and scenarios and POST /plan handles study tasks. GET /skills supplies canonical labels and GET /evaluation returns aggregates. Invalid inputs return validation errors. The app runs without an external inference service.

## 10. Screenshots of the Application

The [synthetic walkthrough](screenshots/) covers profile review, a confirmed SQL requirement, a 35-point hypothetical gain, a verified two-week SQL roadmap and the measured synthetic benchmark dashboard.

## 11. Challenges Faced

Stage 6 rejects contradictory aliases such as JS marked present and JavaScript marked absent before hybrid scoring. The original skill-only entry point still requires caller review. The small vocabulary misses synonyms and text outside the three descriptions. In a synthetic case, Git coverage outweighed the short phrase “machine learning”. Evaluate weighting with independent labels before making performance claims.

Textless PDFs trigger a paste prompt. Multi-column order and negated mentions require manual review. The participant resolved an eligibility regression by initializing the checklist before the first condition. The final Stage 3 suite passed all 53 tests, including six TypeScript context cases.

## 12. Future Enhancements

Consider semantic matching if deferred, OCR, local occupation coverage and gap-based interview practice.

Product review update, 30 December 2026. The browser screenshots now show the revised local build with synthetic inputs. Historical measurements above belong to the original buildathon exercise. See the [current audit](../PRODUCTION_READINESS_REPORT.md) for current test coverage and scope. No submission or ownership transfer was made.

## Commercial demonstration update, 30 December 2026

The owner commissioned Codex to implement the product expansion following the audit. Codex added 18 coaching specializations, extraction and review changes, a synthetic CPU comparison, the separate static walkthrough, presentation materials, UI, tests and release automation. The original participant's eligibility, coverage, priority and scheduling algorithms remain in use. New weights and benchmark labels are AI-authored examples. No new participant authorship, employer validation, external submission or rights transfer is claimed. Earlier stage notes describe the historical build. See PRODUCTION_READINESS_REPORT.md for current scope.
