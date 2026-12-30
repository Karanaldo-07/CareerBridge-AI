# Data sources

## Stage 4 public inputs

Downloaded both CSV files on 2026-12-14 from the [O*NET® 31.0 Database and license notice](https://www.onetcenter.org/database.html). The publisher licenses the downloadable tables under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

| Table | Intended use | Limit |
| --- | --- | --- |
| Occupation Data | Select three occupations by O*NET-SOC code. Retain title and description for text matching. | US occupation profiles can differ from local graduate vacancies. |
| Software Skills | Join on occupation code and review software examples for the skill dictionary. | Association or demand flags do not establish required proficiency or mandatory criteria. |

Use the downloadable database files only. The notice does not extend automatically to other site content. Prefer one version and shared identifiers to avoid mapping unrelated taxonomies.

## Reproducing the catalog

Save the unmodified files in ignored `data/raw/31.0/`. The loader and tests use the checked-in JSON without network access. Only rebuilding needs the CSVs.

| CSV | Rows | SHA-256 |
| --- | ---: | --- |
| [occupation_data.csv](https://www.onetcenter.org/dl_files/database/db_31_0_csv/occupation_data.csv) | 1,016 | `a09eae1d6609686e44e05b7290993a1c8b523d8ca224bc0eedc194c855c3ee02` |
| [software_skills.csv](https://www.onetcenter.org/dl_files/database/db_31_0_csv/software_skills.csv) | 31,821 | `6aabb96b464288db849580e6510530efff3f80e25dde2bb23f1fc36bb526b016` |

Run `.\.venv\Scripts\python.exe -m backend.build_catalog` from the project root. It validates both files, joins by occupation code, verifies titles and replaces only `data/onet-31.0.json`. Participant decisions are stored separately.

| Code | Occupation | Original examples | Mapped skills | Unmatched examples |
| --- | --- | ---: | ---: | ---: |
| 15-1252.00 | Software Developers | 430 | 25 | 405 |
| 15-2051.00 | Data Scientists | 87 | 20 | 67 |
| 15-1254.00 | Web Developers | 251 | 22 | 229 |

All three codes joined. Counts are per occupation and can include the same technology across roles. The importer matches entire labels against the shared vocabulary plus five source-only expansions in `backend/catalog.py`. Stage 4 added Google Angular (normalized to Angular) and Vue.js for both developer occupations. Only Web Developers uses them in a selected group. Original labels remain available for review. Unmatched examples, demand flags and employer rules do not determine weights. The limited vocabulary can make roles look more similar than they are.

## Credit to keep with the data and show in the future app

CareerBridge AI adapts the [O*NET® 31.0 Database](https://www.onetcenter.org/database.html) from the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). CareerBridge AI selected occupations, joined examples and normalized software names. USDOL/ETA has not approved, endorsed or tested these modifications. O*NET® is a USDOL/ETA trademark.

## Other inputs

Codex authored 15 fictional work narratives in data/synthetic-15.json on 2026-12-15 for the requested blind benchmark. They contain no real resumes or employer records. The worksheet uses the existing canonical vocabulary and three occupation IDs. Labels must come from the participant. Record aggregate results separately from real-world evidence.

Resumes and vacancy text are private session inputs. Do not republish them or scrape postings. Record a confirmed requirement's supporting excerpt in session memory only. Use participant-reviewed study estimates with their rationale. No real-world evaluation corpus has been selected. Obtain permission for real examples, remove identifiers, and keep labels independent of model outputs.

## Expanded career paths

The original JSON and selection counts above are frozen for historical reproducibility. The expanded library adds 18 coaching paths over the same release. Run `python -m backend.paths` with the checked source CSV present to regenerate [path-sources.json](data/path-sources.json). The importer verifies SHA-256 before extracting exact titles, identifiers and descriptions. Across both libraries there are 14 distinct source occupations and 21 paths.

[paths.txt](data/paths.txt) records a specialization name, related occupation code, example exercise, primary skills (weight 2) and supporting skills (weight 1), separated by pipes. A tilde groups interchangeable study options. The goal, crosswalk, aliases and technology groups are AI-authored curriculum suggestions. They are neither publisher-defined occupations nor claims about Indian hiring frequency, required credentials or employer policy. The text index adds the editorial title and example goal to each specialized description. Several paths share an underlying occupation.

The separate dev, eval and challenge TSV files contain AI-authored fictional narratives with one expected path and a canonical skill list per line. The challenge set was used during error correction. It cannot serve as an independent test. The three public scenarios in backend/showcase.py are fictional teaching examples, independent of any actual job listing. No historical human worksheet labels were imported.
