# Project status

Updated: **2026-12-01**. **Final local portfolio and technical submission release ready.** The complete application is implemented and verified locally. No public deployment has occurred; public authenticated data hosting is outside this release.

## Completed application

All nine workspace pages are functional: executive dashboard, Data Studio, Business Analytics, ML Laboratory, Demand Forecasting, Inventory Intelligence, Scenario Simulator, deterministic Business Copilot and PDF/CSV Reports. Landing-page one-click synthetic demo and compatible user uploads exercise the same shared API services. The official five-node logo, cinematic intro, themes, responsive navigation and existing design system are preserved.

- CSV/XLSX ingestion, flexible optional mapping, validation, date/numeric normalization, duplicate/quarantine choices, quality summaries, original preservation, processed exports and local SQLite persistence.
- Actual filtered revenue/quantity trends, growth, product/category performance, calendar patterns, variability and supported gross-profit calculations with coverage.
- Four reproducible models: weekly seasonal naive, Linear Regression, Random Forest and XGBoost. Past-only lag/rolling/calendar features, chronological evaluation, validation-only selection and independent MAE/RMSE/R²/MAPE/WAPE. Persisted fitted models, comparison metrics, actual/predicted values, forecast results and metadata.
- Product/aggregate forecasts up to 90 days where history supports the horizon. Existing model runs reused across horizon changes and restarts; reprocessing/deletion invalidates runs.
- Stock risks, safety stock, reorder quantities, days cover, historical-revenue ABC classes, slow-moving flags, supplier lead assumptions and understandable recommendations. Uses saved forecast demand or disclosed historical fallback.
- Functional financial and supplier-delay/replenishment scenarios; deterministic supported-question Copilot without a paid LLM/API key; genuine PDF/CSV exports.
- Added repeatable upload fixtures in `docs/sample-data/` (CSV and XLSX, 140 synthetic rows using alternate business column names) plus `scripts/generate-upload-samples.py` for testing the full mapping → validation → analytics workflow without real customer data.

Current model methodology: `docs/accelerated-core.md`. Older three-model documents/evidence are historical.

## Final release fixes and verification

Fixed cold-report inventory using fallback demand before its selected forecast was initialized. Added a streamed request-body cap before multipart parsing so missing Content-Length does not bypass the early limit. Corrected outdated authentication roadmap copy. No interface redesign or major feature expansion.

- **58 backend tests passed** (3.45s; one upstream TestClient deprecation warning).
- **16 Chromium browser tests passed** against the production frontend, covering demo/upload through model comparison, forecasting, inventory, scenarios, Copilot and exports, plus data/branding/navigation regressions.
- **TypeScript and production build passed**, with 12 static pages. Build refreshed after the final factual UI copy correction.
- **40 viewport/theme/page checks passed**, no document overflow or page exceptions; six screenshots retained. Four scientific figures and all three exported PDF pages visually inspected.
- Docker Compose configuration validates. Container image builds/runtime are **not verified**. No remote CI or public deployment claimed.

Actual outcomes and boundaries: `docs/verification.md`.

## Genuine synthetic results

Seed 20261129; 2,190 rows / six products / 365 daily observations in 2025. Split: 309 training / 28 validation / 28 test days; first 14 training days initialize lags. Selection uses validation MAE only.

| Target | Selected model | Test MAE | Test RMSE | Test R² | Test MAPE |
| --- | --- | ---: | ---: | ---: | ---: |
| P001 | Random Forest | 3.2321 | 3.8493 | -0.3825 | 32.8961% |
| Aggregate observed quantity | XGBoost | 9.1218 | 11.9000 | 0.0343 | 9.0139% |

MAPE covers all 28 nonzero test observations per target. P001's negative R² is weak performance, not a success claim. No real-world validation or business impact is established. Independent test results were not used to reselect models.

## Submission and portfolio artifacts

- `README.md`: complete overview, architecture/stack, screenshots, installation/startup, demo, API, actual metrics, testing and limits.
- `docs/submission/TECHNICAL_REPORT.md`: concise Samsung Innovation Campus technical source material covering all requested academic sections.
- `docs/submission/figures/`: four PNG/SVG figures; `tables/`: eight comparisons, 448 actual/predicted rows, 180 daily forecasts and eight horizon totals.
- `docs/submission/results/`: genuine preprocessing/EDA/models/forecasts/inventory/scenario/provenance JSON, layout verification and sample three-page business PDF.
- `docs/submission/screenshots/`: six desktop/mobile light/dark screenshots containing synthetic data only.
- `docs/submission/README.md`: evidence index and regeneration instructions. `docs/API.md`: endpoint and workflow guide.
- `deploy/README.md`, Dockerfiles and root Compose: private container preparation and explicit public-hosting prerequisites; no service deployed or purchased.

## Startup and remaining limitations

After installing dependencies as documented, run **`npm run dev`** from the root and open **http://127.0.0.1:3000**. Select **Launch live demo** or upload CSV/XLSX. No account/API key is required. Stop an existing preview server before starting another on the same ports.

Final smoke verification on 2026-12-01 started both local servers successfully: API health returned HTTP 200 and the frontend returned HTTP 200. The focused recruiter demo path passed in 8.8 seconds, covering the landing demo, aggregate/product forecasting, inventory assumptions, scenario controls, deterministic Copilot and PDF/CSV exports.

No blocker remains for local demonstration or the requested technical evidence package. Forecasts need at least 42 consecutive usable daily quantities; horizon cannot exceed history length; history cap is 1,095 days. Aggregate scope requires compatible units. Test blocks are at most 28 days; independent 60/90-day accuracy remains unestablished and bands are heuristic. Inventory evaluates at most 200 products, ABC up to 500; absent fields and misaligned stock snapshots limit recommendations. No on-order/reserved stock or supplier variability is invented.

Workspace keys are not authentication. Keep API data private; production data routes remain disabled. SQLite/originals/trusted model artifacts need persistent private storage; ephemeral disks/multiple replicas are unsupported. Public hosting, real-world evaluation, calibrated long-horizon uncertainty and broader device/load/security audits remain future work. Optional UI extensions are not required for the completed local workflow. PLANS.md lists only future scope.
