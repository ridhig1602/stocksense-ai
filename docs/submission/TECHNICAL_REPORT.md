# StockSense AI — technical submission report

Samsung Innovation Campus project evidence · Release date: 30 November 2026.

This document describes the implemented local application. All numerical examples and model evaluations below use generated synthetic data. They are not real-world validation. Figures, CSV tables and machine-readable results accompany this report; no student, institution, supervisor or approval details are inferred.

## Abstract

StockSense AI is a local, industry-independent business intelligence application that connects tabular data engineering with historical analysis, supervised demand forecasting and inventory decision support. A Next.js interface and FastAPI services support the complete workflow from CSV/XLSX ingestion to model comparison, forecasts, hypothetical scenarios and downloadable reports. Four bounded forecasting methods share chronological evaluation and past-only features. A deterministic question interface provides calculated business answers without a paid language model. The implementation demonstrates reproducible engineering and an accessible analytical workflow; its synthetic evaluation exposes limited predictive accuracy and does not establish operational business benefits.

## Problem statement

Businesses often hold sales and inventory information in inconsistent spreadsheets. Missing fields, ambiguous dates, duplicate records and disconnected analysis make it difficult to trace a recommendation back to its data. A useful decision-support tool must expose data quality and assumptions, distinguish historical facts from forecasts, and avoid presenting unavailable fields as measured values. The project addresses this workflow problem without assuming a particular company, industry or region.

## Objectives

1. Ingest heterogeneous tabular files with explicit mappings, reproducible preprocessing and preserved originals.
2. Calculate understandable historical KPIs and filtered exploratory analysis.
3. Compare a baseline and three machine-learning estimators without future-data leakage or test-driven selection.
4. Translate available demand and stock evidence into explainable replenishment estimates and hypothetical scenarios.
5. Provide a complete local demonstration and export genuine evidence for technical review.

## System architecture and technology stack

```mermaid
flowchart TD
  UI[Next.js / React / TypeScript browser interface] --> API[FastAPI / Pydantic API]
  API --> ING[CSV / XLSX parser, mapping and preprocessing]
  ING --> DB[(SQLite metadata, processed data, model artifacts)]
  ING --> RAW[Private original files and provenance hashes]
  DB --> EDA[Historical analytics]
  DB --> ML[Shared chronological forecasting pipeline]
  ML --> INV[Inventory and scenario services]
  EDA --> OUT[Deterministic Copilot / PDF and CSV reports]
  INV --> OUT
  ML --> DB
```

The monorepo separates `apps/web` and `apps/api`; root scripts orchestrate local startup. The frontend uses Next.js 16, React 19, TypeScript, Tailwind, Geist and Radix/CVA-compatible primitives. API services use Python 3.13, FastAPI/Pydantic, Pandas, NumPy, OpenPyXL, scikit-learn, XGBoost, joblib and SQLite. ReportLab produces PDF summaries; SVG charts serve the UI. pytest and Playwright verify calculations and browser flows. Matplotlib is an optional evidence-authoring dependency, not an application runtime requirement. Exact runtime versions are locked in repository manifests.

The API exposes reusable services rather than duplicating calculations in page components. Locally generated model artifacts and metadata are persisted; horizon changes reuse training results. Reprocessing or deleting a dataset invalidates its saved runs. There is no external account, language-model API, cloud database or distributed training service.

## Dataset and preprocessing

The reproducible commerce demonstration uses seed **20261129**, six generic products and 365 daily dates from **2025-01-01 through 2025-12-31**, producing **2,190 records**. Its currency label is INR and quantity label is units; these are configurable presentation semantics, not currency or physical-unit conversions. The synthetic generator supports repeatable demonstrations, not claims about a real business.

CSV and XLSX ingestion supports alias suggestions and manual column mapping, optional canonical fields and retained custom columns. Parsing normalizes selected date conventions and numeric formats. Review exposes missing/invalid values, exact duplicates and outlier flags. User choices determine duplicate handling and quarantine; missing optional observations are not statistically imputed. The original file is retained with a SHA-256 provenance hash, separately from processed records. Formula-bearing XLSX files are rejected; CSV exports neutralize formula-like text. Upload/parser resource limits bound file size, rows, columns, cells and expanded workbook size.

This clean synthetic run retained **2,190 rows**, with **zero missing mapped values, duplicates or excluded records**. Its descriptive quality score is **100/100**. The score weights valid-row ratio (50%), mapped-field completeness before derivation (30%) and exact-source uniqueness (20%); it is not a guarantee of model suitability. Malformed, duplicate and incomplete input behavior is covered separately in tests. Full summaries and processing options are saved in [preprocessing.json](results/preprocessing.json).

## Exploratory data analysis

The application calculates date-filtered daily/weekly/monthly trends, product/category performance, growth, calendar patterns, variability and gross-profit measures where sufficient fields exist. Coverage accompanies calculations; cost-incomplete rows do not silently become zero-cost sales. Gross profit excludes operating expenses and is not net profit. Calendar aggregations describe observed history rather than proving a recurring causal seasonal effect.

The synthetic history contains total quantity **38,916**, revenue **1,524,564.00 INR**, gross profit **655,562.52 INR** and gross margin **43.00%** on complete rows. Product P006 has the greatest observed revenue (**515,515.00 INR**) and quantity (**9,373**). March has the highest monthly quantity in this generated year. The regular margin follows the demo generator's cost construction and does not demonstrate pricing optimization.

![Monthly observed quantity and revenue](figures/monthly-eda.png)

[EDA JSON](results/eda.json) contains computed values and coverage. Filtering changes the underlying service calculation, not just the chart display.

## Machine-learning methodology

Forecast targets are daily observed product quantity or aggregate observed business quantity. Product scope requires product identity; aggregate scope requires compatible units and does not guarantee complete catalogue coverage. At least **42 consecutive observed non-negative daily values** are required. Gaps and incomplete/negative demand observations are not fabricated as zero sales. Usable history is capped at 1,095 days.

The saved demonstration uses **309 training, 28 validation and 28 independent test days**. The first 14 training days initialize features, leaving 295 supervised training rows. Supervised features include lags 1, 7 and 14; shifted rolling means/standard deviations over 7 and 14 days; known calendar encodings and a time trend. No future observed target enters a feature. Validation and test are recursive multi-step forecasts: after their origin, lag values use predictions rather than later actual values.

| Method | Practical configuration |
| --- | --- |
| Weekly seasonal naive | Repeats available weekly seasonal history; baseline comparator |
| Linear Regression | Ordinary linear regression on the shared past-only feature matrix |
| Random Forest | 64 trees, maximum depth 6, minimum leaf size 2, seed 42, one worker |
| XGBoost | 80 trees, maximum depth 3, learning rate 0.05, histogram trees, seed 42, one worker |

Models fit training history to evaluate validation forecasts. The winner is selected using **unrounded validation MAE only**. Each method is then refitted on training plus validation history for independent test forecasts. Deployment artifacts are subsequently refitted on all usable history. Independent test results remain separately stored; deployment refitting does not replace evaluation predictions. No expensive parameter search or test-driven retuning was performed.

MAE measures average absolute error in quantity units; RMSE penalizes larger errors; R² compares squared error with the actual test-mean reference. R² is unavailable for constant actuals. MAPE excludes zero actuals and reports its coverage; WAPE is retained when its denominator is defined. Features, parameters, split details, dependency versions, predictions and fitted artifacts are persisted for reproducibility. See [current detailed methodology](../accelerated-core.md).

## Model comparison and actual evaluation metrics

| Target / method | Validation MAE | Test MAE | Test RMSE | Test R² | Test MAPE |
| --- | ---: | ---: | ---: | ---: | ---: |
| P001 / seasonal naive | 3.1786 | 3.3214 | 3.9234 | -0.4362 | 42.7470% |
| P001 / Linear Regression | 2.4508 | 2.9500 | 3.2893 | -0.0095 | 36.3166% |
| P001 / **Random Forest (selected)** | **2.3271** | 3.2321 | 3.8493 | -0.3825 | 32.8961% |
| P001 / XGBoost | 2.5638 | 3.1160 | 3.7150 | -0.2877 | 31.6735% |
| Aggregate / seasonal naive | 10.8214 | 9.7500 | 12.2868 | -0.0294 | 9.8419% |
| Aggregate / Linear Regression | 11.8277 | 7.4441 | 8.9639 | 0.4521 | 7.9097% |
| Aggregate / Random Forest | 9.4787 | 11.2655 | 13.8374 | -0.3057 | 11.0046% |
| Aggregate / **XGBoost (selected)** | **8.8375** | 9.1218 | 11.9000 | 0.0343 | 9.0139% |

Each test MAPE uses 28/28 nonzero actuals. Random Forest's negative P001 R² means that its squared error exceeds that of the test-mean reference. Aggregate XGBoost has only a small positive R². Linear Regression has lower test error in both examples but was not selected retrospectively; using the test to choose it would invalidate the selection protocol. The discrepancy between validation and test illustrates the limitations of a single short evaluation period.

![Validation and independent test comparison](figures/model-comparison.png)
![Selected-model held-out actual and predicted values](figures/actual-versus-predicted.png)

The [comparison CSV](tables/model-comparison.csv) contains eight model/target combinations. [Actual-versus-predicted CSV](tables/actual-versus-predicted.csv) contains 448 rows across two targets, four models, two evaluation splits and 28 dates per split. These are saved model outputs, not manually constructed performance claims.

## Forecasting results

Deployment forecasts begin **2026-01-01**, immediately after the saved history ends. The dates are relative to that dataset, not a claim of current demand or observed 2026 results.

| Horizon | P001 / Random Forest predicted quantity | Aggregate / XGBoost predicted quantity |
| --- | ---: | ---: |
| 7 days | 74.2922 | 725.3705 |
| 30 days | 314.8601 | 3,084.8753 |
| 60 days | 629.3472 | 6,206.8643 |
| 90 days | 949.7020 | 9,291.5212 |

![Recursive future estimates](figures/forecast-90-days.png)

[Daily forecasts](tables/daily-forecasts.csv) contain 180 future estimates across two targets; [horizon totals](tables/forecast-horizons.csv) contain eight totals. Bands use ±1.96 validation RMSE with a non-negative lower bound; they are heuristic and uncalibrated. Held-out evaluation covers at most 28 days, so independent 60/90-day accuracy has **not** been established. Forecasts are estimates, not observed outcomes.

## Inventory optimization methodology

The implementation supplies bounded decision support rather than solving a global procurement optimization problem. For each eligible product, demand uses a matching persisted 30-day forecast when available; otherwise it uses the observed trailing-28-day mean. Opening inventory does not train every product. The latest dated lead time is used where supplied, otherwise a disclosed default of 7 days applies. The default review period is 14 days and service level 95%.

With mean daily demand `d`, observed trailing-28-day standard deviation `s`, lead time `L`, review period `R` and normal service factor `z`:

- Safety stock: `z × s × sqrt(L)` (rounded for the recommendation).
- Reorder point: `d × L + safety stock`.
- Coverage target: `d × (L + R) + safety stock`.
- When stock is at/below reorder point, suggested purchase is `ceil(max(0, target − stock))`.
- Days of inventory remaining: stock divided by positive mean demand; unavailable cases remain explicit.

Stock above twice the coverage target is flagged as excess. Slow-moving flags use positive stock with coverage greater than the configured threshold (default 90 days), including zero-demand cases. ABC classification uses complete, non-negative historical product revenue: A covers the first 80%, B through 95%, including each threshold-crossing product, and C the remainder. It does not annualize or invent unavailable revenue.

Stock snapshots misaligned with the last demand date suppress purchasing quantities. On-order quantities, reservations, minimum-order constraints, supplier variance and lost sales are not inferred. At most 200 products receive inventory calculations; ABC exposes up to 500. The synthetic evidence reports no at-risk products among six evaluated products, which is a generated example rather than a stockout-reduction result. See [inventory evidence](results/inventory.json).

## Application functionality and scenarios

Nine functional workspace pages connect data preparation, executive KPIs, filtered analytics, model comparison, forecasts, inventory, scenarios, Copilot and reports. A one-click demonstration requires no account; compatible user uploads follow review and processing before analysis. The official logo, cinematic opening, keyboard navigation, reduced-motion preferences and light/dark themes remain intact.

Financial scenarios apply hypothetical demand, price and cost changes to supported complete rows. Supply scenarios shift supplier arrival by a delay, apply a planned receipt and estimate pre-arrival shortfall, net stock and coverage; negative balances represent backlog. These are explicitly labelled estimates, not causal simulations or purchase orders. [Saved supply scenario](results/supply-scenario.json) records actual calculated demonstration output.

Copilot uses deterministic intent handling for supported analytics questions and discloses unsupported requests. It is not a generative language model. PDF/CSV reporting includes provenance, calculated KPIs, inventory assumptions and an optional selected-product forecast. A [three-page sample PDF](results/sample-business-report.pdf) is included.

## Testing and release verification

The final native release passed **58 backend tests**, **16 Chromium browser tests**, the TypeScript check and the production frontend build (12 static pages). Browser regression includes the landing demo, independent CSV upload/validation/processing, analytics, all four model names, aggregate forecasts, inventory assumptions, financial/supply scenarios, unsupported Copilot intents and PDF/CSV exports. Other browser tests cover Data Studio, themes, navigation, keyboard/reduced-motion behavior and branding.

Forty route/viewport/theme combinations (landing and nine workspace pages; 1440×1000 desktop and 390×844 mobile; light and dark) were checked for document overflow and browser exceptions. Six screenshots were retained. All four report figures and all three exported PDF pages were visually inspected. This does not constitute exhaustive accessibility, device, load or penetration testing.

Two genuine release defects were corrected: report inventory could use a fallback demand source before its selected forecast had been computed; request limits could depend on declared Content-Length before parsing. Reports now initialize the selected forecast before inventory, and an ASGI body limit also rejects oversized streamed requests before multipart parsing. Focused regressions cover both. Existing ownership, production-route guard and ingestion tests remain passing. One upstream Starlette TestClient deprecation warning remains, without test failures.

Docker Compose configuration validation passed. Container image builds/runtime and remote CI have not been exercised. No public deployment occurred. Details and reproducible commands are in [verification record](../verification.md) and the root README.

## Limitations

Evaluation uses one synthetic dataset and two targets, with a single chronological validation/test split. Product accuracy is weak; no real-world business impact, external benchmark superiority or calibrated long-horizon reliability is established. Missing dates are not zero-filled, and quantity aggregation requires compatible units. Profit excludes operating expenses. Inventory assumes a simplified demand/lead-time relationship and cannot account for unavailable operational fields.

Workspace keys provide local separation, not authentication. SQLite/original files/model artifacts require persistent private storage; ephemeral disks and multiple replicas are unsupported. Models are trusted internally generated joblib artifacts, never uploaded model files. Data routes are disabled in production mode until real identity/isolation and deployment controls are implemented. The release is ready for a **local portfolio demonstration and factual technical submission**, not unrestricted public data hosting.

## Future scope

Evaluate appropriate independent public or consented business datasets; add rolling-origin and longer-horizon evaluation; investigate intermittent demand and calibrated uncertainty; incorporate explicit supplier/on-order constraints. Richer model-history views and aggregate report controls are optional extensions. Public hosting would first require separately approved authentication/isolation, abuse controls, persistence/backups and operational security work. None of these are claimed as completed features.
