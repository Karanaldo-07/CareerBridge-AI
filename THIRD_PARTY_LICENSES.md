# Third-party material

This inventory describes dependencies and attributions. It grants no license to the CareerBridge AI source, brand or contributor work. Confirm competition terms and contributor rights before any commercial distribution. Preserve original notices when redistributing software. Obtain counsel for the proposed transaction.

## Occupational data

CareerBridge AI adapts the [O*NET® 31.0 Database](https://www.onetcenter.org/db_releases.html) from the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). We selected descriptions, joined workplace software examples, normalized labels and added editorial practice paths. USDOL/ETA has not approved, endorsed or tested these changes. O*NET® is a USDOL/ETA trademark. See [provenance](DATA_SOURCES.md) and the publisher's [license and exceptions](https://www.onetcenter.org/license_db.html). The permission applies to the licensed data, not an endorsement or rights in external employer content.

## Client distribution

The [notice generator](frontend/notices.mjs) reads installed license files. Both builds include notices.txt, linked in the footer. Check the [published notices](https://karanaldo-07.github.io/CareerBridge-AI/notices.txt) against the lock on every update.

| Component | License |
| --- | --- |
| React, React DOM, Scheduler | MIT |
| Lucide React | ISC with inherited Feather MIT credit |
| Manrope variable font | SIL Open Font License 1.1 |
| pdf-lib, @pdf-lib/standard-fonts, @pdf-lib/upng | MIT |
| pako, tslib | MIT notice for pako and 0BSD for tslib |

Vite, TypeScript, ESLint, Prettier, Playwright and axe-core are development tools. Their installed notices remain in node_modules. No browser executable is distributed with the walkthrough.

## Python and infrastructure

FastAPI and Pydantic use MIT. Uvicorn, scikit-learn and pypdf use BSD terms. See [the lock](requirements.lock) for dependencies. The browser build does not bundle Python, model weights or native scientific libraries. This repository installs dependencies from their publishers. Before distributing a workstation environment, collect and validate the installed wheel notices including NumPy and SciPy native components, Python and operating system libraries. Review all nginx image layers before shipping a container. No comprehensive binary redistribution clearance is claimed.

## Optional benchmark models

| Model and pinned source | License and measured use |
| --- | --- |
| [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2/tree/1110a243fdf4706b3f48f1d95db1a4f5529b4d41) | [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0). Local ONNX comparison only. |
| [bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5/tree/5c38ec7c405ec4b44b94cc5a9bb96e735b38267a) | [MIT](https://opensource.org/license/mit). Local ONNX comparison only. |

Both model cards specify permissive terms allowing commercial use subject to their conditions. Preserve MIT copyright and permission notices. For Apache distribution include the license, retain relevant notices including any applicable NOTICE and identify modifications. Review dataset provenance, third-party rights and suitability before a commercial model deployment. Neither model ships in the application or repository. The benchmark used ONNX Runtime and Hugging Face Tokenizers separately from the production install.
