# Accelerated core implementation — 2026-11-30

This is the current backend methodology. It supersedes the earlier three-model descriptions in integration documentation. Existing ingestion, analytics, optional-field behavior, persistence, premium UI and deterministic Copilot remain in place. No accounts, cloud database, external AI calls, authentication or deployment were added.

## Shared forecasting pipeline

`app/intelligence/models.py` compares **Weekly seasonal naive, Linear Regression, Random Forest, XGBoost**. All use the same chronological origins. The learned models use lag 1/7/14, mean and population standard deviation over the previous 7/14 days, weekday/month sine/cosine, and a time trend. Every feature is strictly prior to its target; the first 14 observations are feature warmup. Validation, independent test, and future multi-step predictions recurse on predicted values rather than inserting future actual observations.

At least 42 consecutive observed days are needed, capped at 1,095. Each validation/test block has `min(28,max(7,floor(n/5)))` days; remaining earlier days are training. Models fit training to predict validation, select by unrounded validation MAE only, refit on train+validation for independent test evaluation, then refit all four on the complete usable history for deployment. Never select using test performance. Negative outputs are clipped at zero. Missing dates/quantities and negative observed quantities break continuity; no synthetic zero-sales history is created.

Fixed defaults: seed 42; Random Forest 64 trees, maximum depth 6, minimum leaf 2, one worker; XGBoost 80 trees, depth 3, learning rate .05, hist method, full row/column sampling, one worker. Linear Regression is ordinary least squares; seasonal naive repeats the final week. No grid search. An explicit request trains one target at a time under a process lock; opening Inventory does not train a catalogue.

MAE and RMSE use all held-out points. R² is unavailable for fewer than two or constant actuals. MAPE excludes zero actuals and returns its nonzero-row count; all-zero MAPE is unavailable. WAPE remains available for compatibility when absolute actual sum is positive. The heuristic prediction band is ±1.96 validation RMSE with lower bound zero, **not calibrated coverage**. All model validation/test predictions are retained, not only the winning model's results.

Forecasts support 1–90 days (UI includes 7/14/30/60/90) provided observed-history length is at least the requested horizon. Long-horizon predictions are genuine recursive outputs; because held-out blocks are at most 28 days, 60/90-day accuracy is **not independently established**. A negative test R² is reported honestly and means worse squared error than the test-mean reference, not a broken metric.

Product scope selects an identifier or name. Aggregate scope sums **observed** daily quantity across the uploaded business records and does not require product IDs. An invalid/incomplete quantity on a known day removes that day from the usable aggregate history. Missing product/date combinations are not invented; aggregate results require compatible units and do not establish complete catalogue capture. Forecast dates follow the dataset's final usable date, not today.

## Persistence and reuse

`model_runs` in the existing SQLite repository holds one current run per owned dataset/target. It stores comparison metrics, splits, all actual/predicted values, 90-day winning forecasts, feature names, seed/parameters, library/pipeline versions, training timestamp, original checksum/synthetic provenance, and compressed joblib blobs of all four **fitted deployment models** plus history. Pickles are generated internally and never accepted from uploads or exposed as an arbitrary deserialization endpoint.

A fingerprint covers usable dates/values, target/scope, omitted-day count, pipeline version and sklearn/XGBoost versions. Horizon changes read the same saved run and slice forecasts; they do not retrain. Process restart still reuses SQLite evidence. Reprocessing and deleting a dataset clear its model rows; new data/version changes invalidate the fingerprint. Pipeline parameter/feature changes require incrementing the pipeline version. A small 24-entry process cache avoids duplicate fitting for identical requests; persisted ownership/provenance remain separate. Model blobs are bounded at 32 MiB/run under the existing conservative 512 MiB repository budget.

Historical test-time model objects are not stored, but their exact predictions and metrics are. Fitted deployment models are retained for all four methods; no final academic public dataset or comprehensive model registry/version history is claimed. Numeric reproducibility is scoped to the locked dependencies/platform.

## Inventory additions

ABC is **historical revenue-contribution classification**, not annualized cost-consumption ABC. Only products with complete non-negative total revenue are eligible. Sort descending; A includes items up to/crossing 80% cumulative value, B through/crossing 95%, C the rest; zero-value items are C when total value is positive. Missing revenue or an all-zero universe gives unavailable classes. Up to 500 classification rows are exposed independently of forecast eligibility.

Inventory uses a matching saved 30-day product forecast if one exists, otherwise an explicitly labelled observed trailing-28-day mean. This avoids expensive implicit training. Existing formulas remain: safety stock = normal service quantile × last-28-day demand SD × sqrt(lead); reorder point = daily demand × lead + safety; target = daily demand × (lead+review) + safety; purchase to target only at/below reorder point. Lead uses latest observed value or visible fallback. A stock snapshot not aligned to the demand date suppresses purchase quantities.

Excess risk means stock exceeds twice target. Slow-moving means positive stock exceeds a configurable demand-coverage threshold (default 90 days), including zero demand. Each row includes ABC class, revenue basis, slow-moving flag, demand method, risk and a plain-language recommendation. At most 200 products receive inventory calculations; exclusions are explicit. No invented prices, on-order stock, reservations or supplier variability.

## Supply scenarios

The existing financial demand/price/cost scenario remains unchanged. New `/supply-scenario` requires a product with usable demand and an aligned stock snapshot, **not financial fields**. Demand change scales baseline daily demand. Arrival = observed/fallback lead + hypothetical supplier delay. Stock before receipt = stock − scaled daily demand × arrival. Planned replenishment is added at arrival; negative balances represent unmet demand/backlog, not silently clamped sales. Shortfall and post-receipt coverage are reported. No actual order is submitted and no delivery/causal forecast is promised.

## API and frontend access

Under `/api/v1/data/datasets/{id}`:

- `GET forecast?product=...&horizon=...&scope=product` or `scope=aggregate` uses the shared persistent pipeline.
- `GET model-evidence` accepts the same parameters and downloads JSON comparison, predictions and metadata.
- `GET inventory` retains service/lead/review parameters and adds `slow_days` (7–730).
- `POST supply-scenario` accepts product, demand_pct (−100…200), delay_days (0…365), replenishment_qty (0…10^12), optional fallback lead/review.
- Existing scenario, Copilot and report endpoints reuse shared services. Ownership checks and production disablement remain unchanged.

The existing frontend now exposes aggregate scope, dynamically displays the four-model comparison including R²/MAPE, exports complete model evidence, shows ABC/slow-moving/recommendation columns, and includes supplier-delay/planned-receipt controls. No redesign or screenshot campaign was needed. Dedicated ABC visual charts, training-history browsing and tuned long-horizon model experiments are optional follow-ups, not required for the data-to-forecast-to-inventory workflow.

## Evidence and local prerequisites

Run `.venv/bin/python scripts/core-evidence.py`. JSON evidence under `docs/core-evidence/` contains provenance, preprocessing, EDA, product/aggregate comparison and predictions, 90-day forecasts, inventory and supply scenarios. Internally generated model blobs persist under Git-ignored `data/core-evidence/catalog.sqlite3`. These are **synthetic demonstration evaluations**, not real-world findings. See PROJECT_STATUS.md for measured results and tests.

New required Python dependencies are scikit-learn, XGBoost and joblib (locks updated). On macOS, XGBoost needs `brew install libomp`; it was installed and imports verified on this machine. No other ML stack or expensive search was added.
