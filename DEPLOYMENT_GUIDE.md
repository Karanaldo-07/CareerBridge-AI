# Deployment and verification

The two builds have separate entry points. Keep the Python server private even when you publish the walkthrough. There is no toggle that turns the private API into a public service.

## Private application

Start in a fresh checkout of main. Use Python 3.12 and Node 24. Windows setup is in the [README](README.md). If the Windows py launcher does not list 3.12, use the full path of a Python 3.12 executable or `uv venv --seed --python 3.12 .venv`. Linux and macOS commands follow.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip check
(cd frontend && npm ci && npm run build)
python -m uvicorn backend.api:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open http://127.0.0.1:8000/ and stop with Ctrl+C. Build before starting the server so it can mount frontend/dist. If the page returns 404, check that index.html exists there and restart. Use trusted PDFs only. No dotenv loader or runtime secret is needed. For occupied ports, change the Uvicorn port and open the matching loopback URL. The performance script expects port 8000.

## Build the walkthrough

From the root with the virtual environment active and frontend dependencies installed, run the following. On PowerShell use npm.cmd for npm.

```sh
python -m backend.showcase
cd frontend
npm run demo
node demo-test.mjs
```

The first step exports three fixed examples into an ignored JSON file. The demo command checks the TypeScript entry point and produces frontend/public-demo with relative paths and license notices. The test starts and closes a local Vite preview automatically. For a manual preview from frontend use `npx --no-install vite preview --outDir public-demo --host 127.0.0.1`. Never publish the repository root, frontend/dist, labels, the Python app or an environment directory.

## Hosting

- **Current site.** [GitHub Pages](https://karanaldo-07.github.io/CareerBridge-AI/) hosts the non-transactional project walkthrough. Only precomputed example data ships. [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) exclude running a business or commercial SaaS on the service. There are no transactions, lead forms or paid user features here.
- **Actions.** Pages uses the GitHub Actions source. The [workflow](.github/workflows/release.yml) tests pushes to main and pull requests. Only main can publish. The artifact path is frontend/public-demo. A failed check prevents publication. For rollback, revert the faulty change on main, rerun CI and check the deployed URL. For an incident, unpublish the site and suspend publication until reviewed.
- **Alternative.** [Render free web services](https://render.com/docs/free) can run containers but may spin down, have usage limits and ephemeral storage. A full personal résumé service needs additional controls and measured capacity. Do not expose the current FastAPI process on any hosted platform.
- **Optional static container.** After building the demo, from the root run `docker build -t careerbridge-demo .`, then `docker run --rm -p 127.0.0.1:8080:8080 careerbridge-demo`. Open http://127.0.0.1:8080/. The image copies only the static build and nginx configuration. The base image is pinned by digest. Review and refresh it during security updates. For remote operation require TLS and review client IP forwarding, quotas, host logs and the image supply chain. The public site uses Pages, independent of Docker.

## Test commands

Run these in a fresh environment at repository root after the builds. Install Ruff and pip-audit separately from the locked app environment. Use Chrome, Edge or Chromium. On Linux CI the runner provides Chrome.

```sh
python -m pytest -q
python -m backend.trial
ruff check backend tests
pip-audit -r requirements.lock --no-deps --disable-pip
gitleaks git --redact --log-opts=--all .
cd frontend
npm audit --registry=https://registry.npmjs.org
npm run lint
npm run typecheck
npm test
node demo-test.mjs
```

The browser suite defaults to .venv in the project root. Set PYTHON_PATH or CHROME_PATH to absolute executable paths if necessary. UPDATE_SCREENSHOTS=1 explicitly refreshes the tracked private screenshots. Otherwise they go to ignored coverage/screenshots. CAPTURE is an optional local directory for demo screenshots. Set DEMO_URL to the published HTTPS base URL including its trailing slash for a clean-context remote run. Never put credentials in these values.

For performance, with an idle private instance on port 8000, run `PYTHONPATH=. python tests/local_latency.py` on POSIX, or `$env:PYTHONPATH=(Get-Location).Path` and then `python tests/local_latency.py` in PowerShell. See the [report](PRODUCTION_READINESS_REPORT.md) for model trial inputs, limitations and actual results. The historical three-profile worksheet remains available at docs/Label-15.html. Do not commit personal labels or publish evaluation overrides.

The Python lock pins versions, including transitive packages, for the tested interpreter. The frontend uses package-lock.json. These are repeatable installations, not promises of bit-identical binaries across platforms. Review license changes, advisory scans, test results and screenshots whenever refreshing a lock.

## Historical offline evaluation

Open docs/Label-15.html locally. The historical worksheet intentionally retains its original 32 labels and three occupations. Review all 15 fictional narratives independently, download the completed ballot into ignored data/private/ and run `python -m backend.benchmark data/private/careerbridge-labels.json`. Without a file argument the command regenerates the blank worksheet. The dataset fingerprint and allowed choices are checked. The current parser has changed, so a new run is not the historical result.

For separately reviewed three-role cases, run `python -m backend.evaluate data/private/cases.json`. The dashboard reads the validated local aggregate before falling back to the packaged snapshot. An existing data/evaluation.json is preserved. Archive it privately before another run. Never commit raw labels. The original buildathon print preview remains available through `node print-draft.mjs` in frontend.
