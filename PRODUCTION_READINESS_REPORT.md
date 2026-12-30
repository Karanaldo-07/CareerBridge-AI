# CareerBridge AI · Production readiness report

**30 December 2026 · READY WITH LIMITATIONS · 78/100**

A supervised, local demonstration with fictional inputs is ready for Agensi.io. Lead with the ability to explain a score, distinguish it from minimum requirements and turn one confirmed gap into a weekly plan. Hold back public uploads, automated screening, commercial accuracy claims and a transfer of rights until the release gates below are closed.

| Review reference | Location |
| --- | --- |
| Repository | [Karanaldo-07/CareerBridge-AI](https://github.com/Karanaldo-07/CareerBridge-AI) |
| Reviewed branch | [audit/agensi-readiness](https://github.com/Karanaldo-07/CareerBridge-AI/tree/audit/agensi-readiness) |
| Original version | [cb7b5f7](https://github.com/Karanaldo-07/CareerBridge-AI/commit/cb7b5f7d8243597a3f062613da4130decf3d2dc1) |
| Corrections | [API, evidence and tests](https://github.com/Karanaldo-07/CareerBridge-AI/commit/37a65bc2e55b9356dfefb38a3355783e5007b45d) · [UI, browser suite and screenshots](https://github.com/Karanaldo-07/CareerBridge-AI/commit/bf285fc732b7eb893170eeb32493253b7cff0e64) |
| Demo | [Local URL after startup](http://127.0.0.1:8000/) · [Two-minute script](README.md#two-minute-demonstration) · [Screenshots](docs/screenshots/) |

No external demo URL was found in source or GitHub metadata. The repository had no homepage, enabled Pages site or GitHub deployments at inspection. The loopback URL refers to the computer running the app. The review used a separate branch and made no change to repository visibility, ownership or the default branch.

## Decision and scoring

These are engineering judgments for a buyer evaluating a local product. They do not measure the probability of a successful hire or the percentage of tests that passed.

| Dimension | Awarded | Reason for deductions |
| --- | ---: | --- |
| Local functionality | 24/25 | Human interpretation still required for ambiguous vacancy clauses. |
| Matching quality | 12/20 | Three occupations, small vocabulary, lexical comparison and no independent real-world labels. |
| Privacy and security | 15/20 | Local safeguards work. Public identity, isolation and untrusted document controls remain incomplete. |
| UX and accessibility | 13/15 | Chromium coverage only. No physical device or assistive technology certification. |
| Reproducibility and performance | 10/10 | Clean Linux checkout, repeatable build and fast single-user flows within the intended scope. |
| Commercial handover | 4/10 | Software rights need agreement, with no hosted product or independent pilot evidence. |
| **Total** | **78/100** | **Ready for a controlled demonstration. Public production release remains blocked.** |

## Verification matrix

PASS means the stated scope was executed successfully. FAIL means a required capability for the indicated use is absent or insufficient. NOT VERIFIED includes features outside the implementation and checks without sufficient evidence.

| Capability | Result | Evidence and boundary |
| --- | --- | --- |
| Setup, build and serving | PASS | Fresh GitHub checkout, new venv, pip check, npm ci, strict tsc, Vite bundle and Uvicorn serving the compiled UI. |
| Sample résumé and pasted text | PASS | Blank submission disabled, failed request retried with text intact. Evidence expansion, original text, review and replacement exercised. |
| PDF browse and drop | PASS | Generated a real text PDF in Chromium, uploaded through the picker and drop surface. Invalid PDF rejected. Unit cases cover encrypted, blank, oversized and over-page-limit inputs. Scans require pasted text. |
| Draft extraction | PASS | Skill aliases, spans, B.E., explicit months, conflicting fields, ambiguous TS and selected negation cases. Drafts still require human review. |
| Profile editing | PASS | Remove and add skills, confirm absence, empty and unknown lists, qualification checkbox, months and invalid negative input. |
| Compare three roles | PASS | Checked all role selectors, score breakdown, partial results and corresponding skill evidence. |
| Vacancy review | PASS | Detect, update targets, mark mandatory, capture quote, edit and require redetection. Blank and unsupported evidence rejected. |
| Eligibility rules | PASS | Confirmed, unmet, unknown and no-rule outcomes. Simulated learning leaves actual eligibility unchanged. Rules depend on reviewed labels. |
| What-if and reset | PASS | Sample vacancy gained 35.0 points for SQL. Reset returned to zero delta. Alternate role gained 15.6 displayed points for Python. |
| Roadmap | PASS | Required gaps first, alternate selection, invalid budget, empty state, network recovery and split scheduling. Five SQL hours at three hours per week produced 3 + 2. |
| Evaluation dashboard | PASS | Reads packaged aggregate or validated local override. Empty, malformed, unexpected-field and inconsistent-count cases tested. |
| Evaluation worksheet and print | PASS | Matched regenerated worksheet and fingerprint. Checked 15 sections, missing-label handling and dummy download. Seven-page print check passed without footer overlap. No labels submitted. |
| Session and navigation | PASS | Brand, stage buttons, workspace, evaluation, edit, clear and fresh profile exercised. Roadmap survives evaluation round-trip. No app cookies or web storage entries after clear. |
| Error recovery | PASS | Browser aborted requests to skills, parse, plan and evaluation. Simulated a non-JSON 503 for analysis. Retrying succeeded on every route. Worker timeout message tested by substitution. |
| Responsive UI | PASS | Six screens at 320, 390, 768, 1024 and 1440 CSS pixels. No document overflow. Seven updated browser captures. |
| External references | PASS | O*NET® and CC BY pages resolved. Both 31.0 source files matched their recorded checksums. In-memory rebuild exactly matched the catalog. |
| Authentication, authorization and database persistence | NOT VERIFIED | No registration, login, user accounts, sessions on the server, SQL engine or database writes exist. The local design intentionally discards profiles. |
| External AI, API credentials and job feeds | NOT VERIFIED | No LLM, provider, key, live listing search or paid integration exists. No credential test applies. |
| Independent outcome accuracy | NOT VERIFIED | No original label file or consented real-world holdout. Current checks cannot establish hiring relevance across populations. |
| Hosted multiuser service | FAIL | No public deployment controls, identity boundary, per-user quotas or isolated upload infrastructure. |
| Public live site and platform compatibility | NOT VERIFIED | No live URL located. Windows launcher and macOS, Firefox, Safari and real touch devices were not run in this Linux audit. |
| Commercial rights package | FAIL | No repository software license or documented sale agreement. Buildathon and contributor rights need confirmation. |

## Execution evidence

The baseline passed 195 tests. The revised suite added 27 tests and moved an existing conflict assertion to the earlier validation boundary. A separate clean clone of commit **bf285fc** reproduced the build and passed **222 tests in 1.39 seconds** with no skips or failures. The browser run printed **Smoke passed** and left the fresh checkout clean. One FastAPI dependency warning concerns the deprecated OpenTelemetry logs import. npm flagged an esbuild install-script policy warning. Neither prevented the build.

| Check | Observation |
| --- | --- |
| Runtime | Linux x86-64, AMD EPYC 9V45 host, Python 3.12.16, Node 24.24.0, Vite 7.3.8, Chromium 158.0.8127.0, Playwright Core 1.66.0 |
| Python | [API and unit regressions](tests/test_readiness.py), [original workflow suite](tests/test_mvp.py) and focused parser, ranking, planning, schema and catalog suites |
| Frontend | [Browser walkthrough](frontend/smoke.mjs) and [failure and navigation checks](frontend/regression.mjs). The built app was used throughout. |
| Lint | Ruff 0.17.8 passed on backend and tests. External ESLint 10.17.0 with TypeScript parser, React hooks rules and selected correctness checks passed on TS, TSX and MJS files. No project ESLint configuration was present. |
| Accessibility | axe-core 4.14.1, WCAG 2.0 and 2.1 A/AA tags on home, review, matches, simulation, plan and evaluation at 320, 768 and 1440 pixels. Zero reported violations in 18 scans. Automated checks cannot establish full accessibility. |
| Visual inspection | [Tablet and desktop design represented by home](docs/screenshots/home.png), [phone](docs/screenshots/mobile.png), [profile](docs/screenshots/review.png), [match](docs/screenshots/match.png), [simulation](docs/screenshots/simulation.png), [plan](docs/screenshots/roadmap.png), [evaluation](docs/screenshots/evaluation.png). |

The walkthrough covers all six primary screens and major controls. This was a sampled workflow review, with no claim to test every possible field combination, file or assistive technology. All test profiles and vacancies were fictional. The raw historical labels were never requested or reconstructed.

## Matching and product quality

The app derives skill mentions from a 32-skill dictionary. A cached TF-IDF index uses three O*NET® 31.0 descriptions. User-reviewed weighted skill coverage supplies 70 points and word overlap supplies 30. Vacancy targets have equal weight. Job checks use separately confirmed rules. If a signal is unavailable, the UI shows a partial result without a full ranking.

Three synthetic résumé and vacancy pairs were parsed and submitted to the API. Five analyses of each pair returned identical full responses. Scores below refer to the **pasted vacancy**, while the first role is the highest ranking catalog occupation.

| Synthetic evidence | First role | Vacancy score | Confirmed rule result |
| --- | --- | ---: | --- |
| HTML, JS, CSS, React and Git. Developed responsive websites. | Web Developers | 96.33 | Eligible for the selected JavaScript and HTML requirements. |
| Python, SQL, pandas, NumPy, scikit-learn and Power BI. Zero months of experience. | Data Scientists | 85.59 | Ineligible under the selected 12-month rule despite strong alignment. |
| Java, Git, SQL, PostgreSQL and Linux. No reviewed education. | Software Developers | 57.26 | Insufficient information for the selected B.Tech rule. |

On 15 bundled narratives, parsing produced 72 distinct skill suggestions counted per profile and flagged three for manual review. Three repeated analyses per narrative were stable. Thirteen had complete hybrid scores. These runs used suggested skills after review flags, so they cannot reproduce a human-labeled evaluation. The [historical aggregate](data/synthetic-results.json) records 64/72 correct extractions against 66 labels and 12/13 top choices accepted for both hybrid and skill-only. No demonstrated ranking advantage over skill-only follows from that snapshot.

The app did not invent vacancies in these runs. It returns three catalog profiles plus the user-supplied vacancy when included. Negated, future and third-party mentions can still be misread. Complex alternatives, equivalent degrees, graduation batch, work authorization, geography, GPA and unentered requirements require manual checks. No automatic employer eligibility claim is justified.

## Defects corrected and retested

| Finding | Correction and evidence |
| --- | --- |
| A known JS skill and missing JavaScript could earn two weight units in the standalone ranking path. | Canonical checks reject contradictions before scoring. Direct eligibility also deduplicates aliases. Regression checks cover schema and ranking guard. |
| Negated or planned skills appeared among preselected facts. B.E. was missed. | Retained mention evidence, held uncertain suggestions out of default UI selections and recognized dotted B.E. and Bachelor of Engineering. |
| Empty vacancy silently produced only three roles. An unrelated exact quote could accompany a mandatory skill. | Require vacancy text and detection, plus a copied excerpt containing the selected mandatory skill names or recognized aliases. The user remains responsible for interpreting the clause. |
| Network failures gave inconsistent messages and a failed vocabulary request had no recovery control. | Added timeout, plain-language recovery, skill retry and in-progress status. Verified all five failure paths and retries. |
| Evaluation navigation discarded the working plan. | Retain the workspace during evaluation. Browser assertions confirm the same weekly allocation on return. |
| A local aggregate override could return arbitrary JSON and the evaluation command could overwrite a previous result. | Enforced a bounded aggregate schema, controlled errors and exclusive creation for evaluation files. |
| PDF decoding shared the application process. Early rejections omitted browser protections. | Short-lived worker, timeout, Linux memory ceiling, uniform headers, loopback and origin checks, bounded in-flight POST work. |
| Obsolete pending planner paths, Windows-only browser scripts and unused environment suggestions. | Removed obsolete pending branches, kept the response contract, added portable executable selection, updated setup and reran the walkthrough. |

## Privacy and security assessment

- **Repository checks.** Scanned tracked text snapshots of both original commits and the audit changes with detect-secrets in offline mode. The three high-entropy findings were two published CSV checksums and the benchmark fingerprint. No confirmed secrets were found. PNG files were outside the text scan. Deleted remote refs, private forks and external service records were outside scope.
- **Dependencies.** npm audit reported zero known vulnerabilities. pip-audit found none in the 29 frozen Python packages, including transitive dependencies. These are point-in-time advisory checks. Recheck before release.
- **Data handling.** The app uses same-origin requests and local fonts. There is no résumé database, app storage or configured external inference. The API deliberately returns the draft and original text to its browser. Visible evidence can contain contact details. Use a clean browser profile, disable third-party extensions, share only synthetic examples, then clear and close the tab. Protect offline evaluation files separately.
- **Defensive verification.** Checked input validation, cross-origin refusal, no-store headers, exhausted capacity and recovery, literal rendering of harmless markup, and instruction-like text leaving eligibility unchanged. There is no SQL interpreter or generative prompt path. No adversarial penetration testing or denial-of-service testing was performed. Public authorization and tenant separation remain unverified.
- **Boundaries.** Four concurrent POST handlers per process, PDF size 5 MiB, ten pages, 50,000 extracted characters, 12-second worker timeout, Linux address-space cap of 512 MiB and 20-second browser timeout. A subprocess shares the OS user and is not a full sandbox. A concurrency cap does not enforce a rate quota. Follow the [OWASP file upload guidance](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) before accepting untrusted uploads.

## Performance

Measured over loopback using [local_latency.py](tests/local_latency.py) on a running Uvicorn process. The first request per row was excluded. Times include the HTTP exchange and client JSON decoding. P95 uses the nearest rank. A one-page generated text PDF and a short vacancy with SQL simulation were used.

| Operation | Warm samples | Median ms | P95 ms |
| --- | ---: | ---: | ---: |
| GET /skills | 30 | 0.70 | 1.28 |
| POST /parse, text | 30 | 0.93 | 1.13 |
| POST /parse, PDF | 10 | 152.82 | 216.97 |
| POST /analyze | 30 | 3.45 | 6.61 |
| POST /plan | 30 | 0.91 | 3.65 |
| GET /evaluation | 30 | 0.87 | 1.75 |

Five clean Chromium pages reached the load event in a median **31.1 ms** on the same machine. The observed home load requested HTML, one script, one stylesheet, one font and the vocabulary. JavaScript was 250.46 kB and CSS 20.07 kB before compression. Vite estimated 79.43 and 8.14 kB gzip respectively. Main-process peak RSS was about 151.5 MiB, excluding child workers and browser. Public network performance, complex documents, throughput and sustained concurrency remain unmeasured.

## Commercial review

**Best fit.** Student placement offices and career coaches can use this as a guided exercise. The clearest differentiator is the transparent link from specific evidence to a change in points, an unchanged real eligibility decision and a time-budgeted practice task. A college pilot could measure whether students correct more unsupported claims and finish practice tasks. Avoid promises about job placement.

**Commercial options.** Validate a paid facilitator workshop, a campus license with maintained role packs, or a supported local installation. Test willingness to pay before building subscription billing. Extending to Indian job families requires local employer review, revised role selections, independently labeled cases and fairness checks.

**Operating costs.** On an existing laptop the current build requires ₹0 per month in external inference, database and hosting fees. Hardware, electricity, internet for setup, staff time and maintenance are excluded. As an illustrative future compute-only budget, [DigitalOcean Basic pricing](https://www.digitalocean.com/pricing/droplets) lists USD 12/month for 2 GiB and one vCPU or USD 24/month for 4 GiB and two vCPUs. Neither configuration has been load-tested here. Secure hosting would add operations, monitoring, isolation, backups where appropriate, domain and applicable taxes. No services were purchased or provisioned.

**Rights and transfer.** The code and JSON assets can be moved technically without API credentials. The repository has no explicit software license. Confirm contributor rights, buildathon terms, name rights and any exclusivity promises in writing. Public copies may already exist. See [GitHub licensing guidance](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository). No license was chosen on the owner's behalf.

The adapted [O*NET® 31.0 data](DATA_SOURCES.md) carries attribution, modification and non-endorsement notices. Preserve the [source](https://www.onetcenter.org/db_releases.html), [CC BY 4.0 terms](https://creativecommons.org/licenses/by/4.0/) and trademark notices. Installed metadata included MIT for React, FastAPI and Pydantic, BSD-3-Clause for scikit-learn, Uvicorn and pypdf, ISC for Lucide and OFL-1.1 for Manrope. Assemble full third-party notices for the exact distribution, including bundled native libraries and fonts. This review is not a legal clearance.

## Release gates, in priority order

| Priority | Remaining work | Acceptance evidence |
| --- | --- | --- |
| High, public use | Keep access local. Before remote uploads, design authentication, user isolation, TLS, quotas, isolated file processing, privacy notices, retention and incident handling. | A staging review using synthetic users, separate access tests, resource limits and documented deletion procedures. |
| High, commercial transfer | Establish contributor and competition rights, software license or assignment, dependency notices and a transfer inventory. | Signed agreement and clean handover package excluding private labels, user files and local secrets. |
| High, hiring claims | Obtain independently labeled, consented and de-identified holdout cases. Compare skill-only and hybrid results, report subgroup errors and abstentions. | Reproducible metrics with denominators, limitations and a human review process. |
| Medium | Validate equivalences and alternatives with local employers. Expand the three-role catalog and check vocabulary coverage. | Versioned role reviews and regression examples for each new rule or skill. |
| Medium | Verify the revised Windows launcher, physical phones, keyboard and screen reader use, and candidate hosting capacity. | Device matrix and measured operating envelope before deployment. |
| Low | Maintain dependency locks and CI, track the upstream telemetry warning, and split the large React workspace component as it grows. | Repeatable automated build, browser and dependency checks for future releases. |

## Run the demonstration

1. Clone the reviewed branch with `git clone --branch audit/agensi-readiness --single-branch https://github.com/Karanaldo-07/CareerBridge-AI.git`. Enter the repository directory.
2. Follow [local setup](README.md#local-setup-and-deployment). No credentials are needed. Confirm that the browser displays the local address and that no private evaluation override is present in the demo checkout.
3. Run the [sample walkthrough](README.md#two-minute-demonstration). Explain the SQL requirement before showing the simulated gain. End by clearing the session and stopping Uvicorn with Ctrl+C.
4. Use the branch link for technical review. Keep the default branch and ownership unchanged until the owner decides to merge or transfer.
