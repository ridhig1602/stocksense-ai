<img src="apps/web/public/brand/logo.svg" width="78" alt="StockSense AI official five-node forecasting symbol" />

# StockSense AI

[![Release checks](https://github.com/your-actual-username/stocksense-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/your-actual-username/stocksense-ai/actions/workflows/ci.yml)

**Local business intelligence, demand forecasting and inventory decision support.**

StockSense AI turns CSV/XLSX business records into validated datasets, historical analytics, reproducible machine-learning comparisons, demand forecasts and understandable replenishment estimates. It is industry-independent: product taxonomy, currency labels, quantity units and date conventions are configurable. It is not a stock-market trading application.

The portfolio release runs without accounts, paid APIs or cloud databases. One click loads a clearly labelled synthetic demonstration. Public authenticated hosting is **not implemented**; keep data APIs local.

## Completed functionality

- **Executive dashboard:** calculated revenue, quantities, growth and supported gross-profit metrics.
- **Data Studio:** CSV/XLSX ingestion, preview, flexible mapping, validation, duplicate choices, missing-value disclosure, quarantine, quality summaries and exports; originals and processed results persist locally.
- **Business Analytics:** date/product/category filters, trends, product/category performance, seasonal patterns and deterministic insights.
- **ML Laboratory:** seasonal naive, Linear Regression, Random Forest and XGBoost; chronological validation/test comparisons, actual-versus-predicted plots and downloadable evidence.
- **Demand Forecasting:** product or aggregate scope, 7/30/60/90-day horizons when history supports them; saved models and results reused across requests.
- **Inventory Intelligence:** stock risks, safety stock, reorder points/purchases, days cover, revenue ABC classes and slow-moving flags with explicit assumptions.
- **Scenario Simulator:** hypothetical demand/price/cost changes and supplier-delay/replenishment estimates.
- **Business Copilot:** supported deterministic analytics intents and suggested questions. It is **not a generative LLM** and requires no API key.
- **Reports:** downloadable PDF/CSV business summaries and model/forecast evidence.

The official five-node logo, skippable opening animation, responsive navigation, light/dark themes and reduced-motion behavior are preserved.

## Screenshots

All screenshots show synthetic demonstration data.

![Demand forecasting in dark mode](docs/submission/screenshots/forecast-desktop-dark.png)
![Business analytics in light mode](docs/submission/screenshots/analytics-desktop-light.png)

[Six release screenshots](docs/submission/screenshots/) include the landing page, Data Studio, model laboratory and mobile inventory view.

## Architecture and stack

```mermaid
flowchart LR
  U[Browser: Next.js / React / TypeScript] -->|Local HTTP API| A[FastAPI / Pydantic]
  A --> D[CSV / XLSX validation and preprocessing]
  D --> S[(SQLite + private originals)]
  S --> B[Historical analytics]
  S --> M[Chronological forecasting pipeline]
  M --> I[Inventory and scenario calculations]
  B --> C[Deterministic Copilot and reports]
  I --> C
  M --> S
```

Frontend: Next.js 16, React 19, TypeScript, Tailwind CSS, Geist, Radix/CVA primitives and SVG charts. Backend: Python 3.13, FastAPI, Pandas/NumPy, OpenPyXL, scikit-learn, XGBoost, joblib, SQLite and ReportLab. Verification: pytest and Playwright Chromium. Exact versions are in `package-lock.json` and `apps/api/requirements.lock`.

```text
apps/web/             Next.js application and browser tests
apps/api/             Shared FastAPI services and backend tests
scripts/              Local startup and reproducible evidence generation
docs/submission/      Academic report, figures, tables, results, screenshots
deploy/               Optional private container configuration and boundaries
data/                 Private local store (Git-ignored; created at runtime)
```

## Installation and startup

Prerequisites: Node.js 22+ (verified on 24.3), Python 3.13 and npm. On macOS, XGBoost also needs OpenMP: `brew install libomp`. Linux needs the platform OpenMP runtime (`libgomp1` on Debian/Ubuntu). Native verification was performed on macOS ARM; other platforms are not independently certified.

From the repository root:

```sh
npm ci
python3.13 -m venv .venv
.venv/bin/python -m pip install -r apps/api/requirements.lock
npm run dev
```

Open **http://127.0.0.1:3000**. The startup command runs the frontend on 3000 and API on 8000. Stop both with Ctrl+C. No environment file or API key is required for the default local workflow.

For a production-mode local preview, run `npm run build`, then start `npm run start --workspace @stocksense/web` and `npm run dev:api` in separate terminals. These commands bind loopback.

## Try the complete demo

1. Select **Launch live demo** on the landing page. It creates and processes reproducible synthetic history and opens forecasts.
2. Visit Data Studio for normalized records, mappings, quality and preprocessing exports; explore Executive Dashboard and Business Analytics filters.
3. Compare all four models in ML Laboratory, change product/aggregate scope and forecast horizon, then inspect Inventory Intelligence and apply assumptions.
4. Calculate financial/supply scenarios, ask a supported Copilot question, and download PDF/CSV reports.

To use your own data, open Data Studio, upload CSV/XLSX, review mapping/validation, then **Confirm & process**. Optional missing fields remain unavailable. Forecasting needs at least 42 consecutive observed non-negative daily quantities; product forecasts also need product identity. Aggregate quantities must have compatible units. Sample schema and upload guidance are available in the application.

For a repeatable upload test, use the generated files in [docs/sample-data](docs/sample-data), or recreate them with `.venv/bin/python scripts/generate-upload-samples.py`.

## Actual synthetic model evaluation

Seed **20261129**; six products, 2,190 rows, 365 daily observations in 2025. Chronological split: 309 training / 28 validation / 28 test days, with 14 training days used for lag warmup. Models are selected on validation MAE only; held-out test results do not influence selection.

| Target | Validation-selected model | Test MAE | Test RMSE | Test R² | Test MAPE |
| --- | --- | ---: | ---: | ---: | ---: |
| P001 | Random Forest | 3.2321 | 3.8493 | -0.3825 | 32.8961% |
| Aggregate observed quantity | XGBoost | 9.1218 | 11.9000 | 0.0343 | 9.0139% |

MAPE covers all 28 nonzero test observations for each target. P001's negative R² indicates worse squared error than the test-mean reference. Linear Regression happens to perform better on the test block; it was **not** retrospectively selected. These are genuine computed synthetic results, not real-world validation or demonstrated business impact.

[All model metrics](docs/submission/tables/model-comparison.csv) · [Evaluation figures](docs/submission/figures/) · [Current methodology](docs/accelerated-core.md)

## Verification and academic evidence

Final native release checks: **58 backend tests passed**, **16 Chromium tests passed**, TypeScript passed, production build passed (12 static pages). Forty page/viewport/theme combinations were checked for overflow and browser exceptions, with six screenshots retained. The three-page PDF export and four evaluation figures were visually inspected. See [verification record](docs/verification.md).

```sh
npm run test:api
npm run build
npm run typecheck
npx playwright install chromium
# Stop existing local servers first; this starts isolated production preview servers.
STOCKSENSE_E2E_PRODUCTION=1 npm run test:e2e
```

The [Samsung Innovation Campus technical report](docs/submission/TECHNICAL_REPORT.md) and [evidence index](docs/submission/README.md) contain preprocessing/EDA results, actual predictions, forecast tables, figures and screenshots. Regeneration commands are documented there. No private uploaded dataset is included.

## API documentation

Interactive OpenAPI: **http://127.0.0.1:8000/docs** while the API runs. [Endpoint guide](docs/API.md) documents ingestion, validation, analytics, models, inventory, scenarios, Copilot and exports. `/api/v1/health` reports infrastructure status only.

## Limitations and deployment

- Local workspace keys separate data but are not account authentication. Production-mode data routes deliberately return 503. Do not expose local-mode data APIs publicly.
- SQLite, originals and trusted fitted artifacts require persistent private storage. Serverless ephemeral disks and multiple replicas are unsupported.
- Uploads are bounded to 10 MiB, 50,000 rows, 100 columns and 1 million cells. Forecast history is capped at 1,095 daily observations; horizon cannot exceed history length. Inventory evaluates at most 200 products and ABC tables expose up to 500.
- Missing dates are not invented as zero sales. Missing cost/stock/lead-time information limits the available metrics. Currency is a label, not exchange-rate conversion; quantities are not automatically unit-converted.
- Test blocks are at most 28 days. Independent 60/90-day accuracy is unestablished. Forecast bands are heuristic, not calibrated prediction intervals. Inventory recommendations are estimates, not purchase orders.
- There is no authentication, multi-tenancy, cloud database, external LLM, notification service or public deployment. Security checks are targeted regression coverage, not a formal audit.

[Deployment preparation](deploy/README.md) includes private Docker Compose and separate frontend/API Dockerfiles. Compose configuration validates; container image builds/runtime have not been tested. No service has been deployed or purchased.

For a hosted synthetic demo, deploy the API with Render and the frontend with Vercel using the prepared `render.yaml` and `vercel.json`. Set `STOCKSENSE_CORS_ORIGINS` on Render to the exact Vercel URL and `NEXT_PUBLIC_API_URL` on Vercel to the exact Render URL, then redeploy the frontend. The Render free tier has temporary storage. Do not upload private data. A public business deployment still needs authentication, isolation, rate limits, persistent storage, backups and deletion controls.

## Final submission checklist

- [ ] Run `npm run dev` and confirm the landing page opens at `http://127.0.0.1:3000`.
- [ ] Use **Launch live demo** and show Data Studio, Analytics, ML Laboratory, Forecasting and Inventory Intelligence.
- [ ] Demonstrate one scenario, one supported Copilot question and PDF/CSV report export.
- [ ] Confirm `npm run test:api`, `npm run typecheck`, `npm run build` and the production Playwright suite pass.
- [ ] Review the [technical report](docs/submission/TECHNICAL_REPORT.md), screenshots and actual metrics.
- [ ] Check `git status` for private datasets, `.env` files or local model/database artifacts before pushing.
- [ ] Replace `your-actual-username` in this badge after creating the GitHub repository.

## Future improvements

Independent public/real business dataset evaluation; rolling-origin and longer-horizon evaluation; calibrated uncertainty; demand models for intermittent series; richer supplier/on-order inputs. Any public hosting first requires an approved authentication/isolation, abuse-control and persistence design. These items are future scope, not release features.
