# CareerBridge AI readiness review

**30 December 2026 · 90/100 for a supervised product demonstration**

[Interactive walkthrough](https://karanaldo-07.github.io/CareerBridge-AI/) · [Build and deployment evidence](https://github.com/Karanaldo-07/CareerBridge-AI/actions/workflows/release.yml) · [Prior 78/100 audit](https://github.com/Karanaldo-07/CareerBridge-AI/blob/b01ca5004e7bc4db5c81f78f8e80ae123e0eab01/PRODUCTION_READINESS_REPORT.md)

**Decision.** Demonstrate the fictional workflow and propose a supervised pilot. Do not market this as an independently validated hiring system or accept public personal résumés. The owner has not granted software redistribution rights.

## Scoring

This is an engineering judgment using the earlier categories. It measures the demonstrated product and release evidence, not the likelihood of employment.

| Area | Points | Evidence and remaining deduction |
| --- | ---: | --- |
| Functionality | 24/25 | Résumé review, career and vacancy comparison, explicit rules, simulation, roadmap, PDF and category feedback. Complex clauses need a person. |
| Matching quality | 16/20 | 21 paths and 146 canonical skills, tested aliases and two offline embedding trials. Small synthetic samples and US occupational context limit generalisation. |
| Privacy and security | 18/20 | Public demo has no personal input or API. Loopback limits, isolated PDF worker, no-store and restricted origins. Shared private hosts, hostile files and public uploads remain out of scope. |
| UX and accessibility | 14/15 | Responsive Chrome walkthrough, keyboard-operable native controls and automated accessibility checks. Physical devices and assistive technology still need review. |
| Reproducibility and performance | 10/10 | Locked application installs, clean GitHub checkout, CI builds, loopback measurements and deployed static browser tests within the intended scope. |
| Commercial handover | 8/10 | Published examples, walkthrough, video, notices, cost assumptions and a pilot proposal. Independent pilot outcomes and contributor agreements remain open. |
| **Total** | **90/100** | **Suitable for demonstration. No unrestricted commercial release.** |

The 95-point goal requires stronger product evidence. Prioritise independent assessment of recommendations and skills with consented local examples, review of weights with Indian employers, and a contributor and competition rights decision. A hosted service using real records also requires a separate security and privacy review.

## What changed

The original non-Git Windows project and the earlier bare archive were preserved. The release fast-forwarded main from cb7b5f7 to the verified b01ca50 without conflicts, then added the [path library and measurements](https://github.com/Karanaldo-07/CareerBridge-AI/commit/f115195), [UI and example walkthrough](https://github.com/Karanaldo-07/CareerBridge-AI/commit/d39c7bf), [deployment](https://github.com/Karanaldo-07/CareerBridge-AI/commit/8030135) and [rule checks](https://github.com/Karanaldo-07/CareerBridge-AI/commit/e512076).

Both original CSV files matched the SHA-256 values in [DATA_SOURCES.md](DATA_SOURCES.md). The frozen three-role catalog and historical worksheet remain available. The UI requests the expanded library. Existing analysis clients keep the three-role response unless they send `expanded: true`. Eighteen editorial paths reference related O*NET® descriptions. Path titles, example tasks and technology weights are coaching suggestions. There is no live job feed.

## Verification record

| Check | Measured result |
| --- | --- |
| Baseline | All 222 original Python tests, the production build and the Chrome walkthrough passed before product changes. |
| Release | **250 tests passed** in a clean Windows environment. Existing coverage retained. The role-count browser check now requires all 21 paths and explicitly checks the three originals. |
| Build | Python 3.12.14, Node 22.16.0, Vite 7.3.8 locally. CI uses Ubuntu, Python 3.12 and Node 24. Fresh locked installation, pip check, strict tsc for both clients, Ruff, ESLint, npm ci and both Vite production builds passed. |
| Private browser | Real Chrome via Playwright. Trusted generated PDF and drop, paste, evidence review, invalid and unknown input, vacancy detection, copied rules, all original role buttons, new filter, side-by-side comparison, simulation, reset, plan, PDF export, evaluation, clearing and network recovery passed. Width checks at 320, 390, 768, 1024 and 1440 CSS pixels. |
| Public browser | Built files and deployed HTTPS site tested in fresh contexts at 320, 390, 768 and 1440 pixels. Exercised three examples, all 21 path selections per profile at desktop, pair comparison, reset, changing practice budget, real PDF and feedback downloads. No upload controls or text forms. All observed page requests were same-site GETs. |
| Accessibility | Eight axe-core scans per public run on landing and scenario screens, WCAG 2.0/2.1 A and AA rule tags. No reported violations in those states. Screenshots reviewed at phone, tablet and desktop widths. No claim of certification. |
| Dependency checks | pip-audit against 30 locked Windows packages and npm audit against the official registry reported zero known vulnerabilities. The configured npm mirror lacked the advisory endpoint. Scans are point-in-time checks, excluding base OS, browser and optional research environments. |
| History and secrets | Gitleaks 8.30.1 with redaction over all locally fetched refs found no leaks. No raw private labels, model weights or credentials staged. A history scanner cannot cover inaccessible refs, external storage or every binary. |
| CI and deployment | [First successful deployment](https://github.com/Karanaldo-07/CareerBridge-AI/actions/runs/52706145716). Pages serves only frontend/public-demo. A later optional container check discovered a startup race. [The corrected run](https://github.com/Karanaldo-07/CareerBridge-AI/actions/runs/52734255952) built the pinned image, waited for nginx and verified headers and POST refusal. The Windows launcher returned HTTP 200 with denied framing. Regenerating the historical worksheet matched the checked-in file. |

The Node 22.16 workstation emitted engine warnings for newer development dependencies. Prefer Node 24. FastAPI reported an OpenTelemetry logs deprecation and the clean Starlette test client warned about the transition from httpx to httpx2. These are maintenance items. No product dependency upgrade or test suppression was used to hide them.

## Measured matching quality

The production rule is 70 × weighted skill coverage + 30 × TF-IDF cosine similarity. It compares the reviewed work summary to the local role index. A pasted vacancy uses that same vocabulary and equal target weights. Partial evidence stays unranked. Eligibility operates on separate confirmed rules. The simulator holds text and actual eligibility constant.

[Development](data/dev.tsv), [evaluation](data/eval.tsv) and [challenge](data/challenge.tsv) examples were generated by AI for this project. Labels are one intended path and a list of canonical skills per narrative. None are independent human annotations. The first 21 evaluation narratives deliberately span the catalog and often use its exact terminology. The remaining eleven are shorter. Treat these as regression checks. The 12 challenge examples informed parser changes, so their final results are in-sample.

| Split | Correct / predicted / labelled skills | Micro precision | Recall | F1 | Current first choice |
| --- | --- | ---: | ---: | ---: | ---: |
| Development, 6 | 17 / 17 / 17 | 100% | 100% | 100% | 6/6 |
| Evaluation, 32 | 103 / 103 / 103 | 100% | 100% | 100% | 27/32 (84.4%) |
| Challenge before correction, 12 | 22 / 30 / 24 | 73.3% | 91.7% | 81.5% | 8/12 |
| Challenge after correction, 12 | 24 / 26 / 24 | 92.3% | 100% | 96.0% | 8/12 |

Micro counts deduplicate per profile and exclude suggestions held for review. The challenge results include one hybrid abstention as a miss. The parser now catches more team ownership, future training and ambiguous context. Ranking did not improve on those cases. Words such as a technology mentioned only in an escalated ticket can still produce false credit. Users should correct the work summary too, because lexical overlap can include a negated term.

| Method | Correct of 32 | Correct of 12 challenge cases |
| --- | ---: | ---: |
| Skill weights only | 26 | 10 |
| TF-IDF only | 21 | 1 |
| Current skills and TF-IDF | 27 | 8 |
| MiniLM only | 19 | 8 |
| Skills and MiniLM | 26 | 9 |
| BGE Small only | 18 | 4 |
| Skills and BGE Small | 27 | 10 |

All methods ranked all 32 evaluation cases. Only TF-IDF and the current hybrid abstained on one challenge case. Ties use ascending role code. The embedding variants use the same 70/30 split with cosine clipped to [0,1]. No method used employer decisions. The historical 15-example dashboard describes a different three-role exercise with reviewed skills. Its numbers cannot be pooled with this study.

**Decision.** Retain the explainable TF-IDF baseline. BGE hybrid tied it on the main set and gained two correct choices on a small, tuned challenge set where skills alone also reached 10/12. MiniLM hybrid lost one main-set match. This evidence does not justify shipping weights or replacing the shared-word explanation. Evaluate again on independently labelled cases with subgroup checks and explicit abstention criteria.

### Reproduce the CPU comparison

Run `python -m backend.trial` in the locked environment for lexical and skill results. For the optional trial, create a separate Python 3.12 environment, install requirements.lock plus `onnxruntime==1.32.0` and `tokenizers==0.22.2`. From each [pinned model revision](THIRD_PARTY_LICENSES.md) save tokenizer.json and onnx/model.onnx side by side, with the latter named model.onnx, in separate ignored directories. Run `python -m backend.trial --models models/minilm models/bge`. No model download occurs during inference.

| Artifact | SHA-256 of tested ONNX file |
| --- | --- |
| MiniLM | `6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452` |
| BGE Small | `828e1496d7fabb79cfa4dcd84fa38625c0d3d21da474a00f08db0f559940cf35` |

ONNX used CPU execution with two intra-op threads, 256-token truncation and no padding for single examples. MiniLM uses mean pooling, BGE uses CLS. The initial padded MiniLM trial was discarded and both models rerun. Embeddings are L2 normalised. Role embeddings are precomputed. On the 32 examples the median lexical ranking took **11.08 ms** including skill explanations. The additional standalone query encoding and dot product took **12.78 ms** for MiniLM and **23.35 ms** for BGE. These timings cover different work and exclude model startup.

## Local service performance

Intel Core i5-10300H on Windows. Sequential loopback requests include JSON decoding. One cold request per row was excluded. P95 uses nearest rank. See [the timing harness](tests/local_latency.py). Analysis compares 21 paths and a fictional vacancy with a SQL simulation.

| Operation | Warm requests | Median ms | P95 ms |
| --- | ---: | ---: | ---: |
| Vocabulary | 30 | 2.64 | 4.41 |
| Text draft | 30 | 2.15 | 2.55 |
| Analysis | 30 | 20.94 | 39.57 |
| Plan | 30 | 2.06 | 2.62 |
| Evaluation | 30 | 2.73 | 3.66 |
| Generated one-page PDF | 10 | 625.09 | 1,868.95 |

These are single-user observations. Network throughput, sustained concurrency, large hostile documents and a production SLA were not tested.

## Commercial boundary

The [security guide](SECURITY_AND_PRIVACY.md) separates the static examples from the private app. The [business model](BUSINESS_MODEL.md) describes a first workshop and cost assumptions. The [license inventory](THIRD_PARTY_LICENSES.md) records attributions. The project adds no paid API or recurring service fee at current usage. No software license, partnership, sale, rights transfer or contact with Agensi.io has been made.
