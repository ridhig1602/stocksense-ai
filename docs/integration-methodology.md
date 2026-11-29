> Historical integration milestone. Forecast models, persistence, inventory demand sources and new scenarios are superseded by [accelerated-core.md](accelerated-core.md). Other integration/UI behavior remains applicable.

# Integrated local application

Updated 2026-11-30. This integration adds the missing forecasting/inventory backend as well as its UI; the incoming repository had only Phase 2 data/EDA modules. It preserves the official logo, introduction, landing experience, shared design tokens, data workflow, themes, and keyboard navigation. No authentication, external database, email, or paid AI API was added.

## Working routes

| Route | Implemented behavior |
| --- | --- |
| `/workspace` | Executive KPIs, coverage, trends and deterministic observations from the selected dataset |
| `/workspace/data` | Data Studio: original upload, CSV/XLSX preview, mapping, validation, preprocessing, history and exports |
| `/workspace/analytics` | Historical business analysis and filters |
| `/workspace/laboratory` | Three-model comparison, chronological split details, MAE/RMSE/WAPE, held-out actual/predicted chart and table |
| `/workspace/forecasts` | Product selection, 7/14/30/60/90-day UI horizons, future demand chart, heuristic range, CSV export |
| `/workspace/inventory` | Assumption controls, stock risks, safety stock, reorder points/quantities, coverage/exclusion reasons, CSV export |
| `/workspace/scenarios` | Historical demand, price and unit-cost proportional what-if calculations; baseline/scenario comparison |
| `/workspace/copilot` | Suggested/free-text questions routed to deterministic supported analytics; no generative LLM |
| `/workspace/reports` | PDF and CSV business summary; optional selected-product forecast |

Unused account Settings and unfinished alert navigation were removed. The landing page and executive dashboard have a one-click **Launch live demo** action. It creates a labelled synthetic dataset and opens working forecasts; no account/upload is required. Repeated launches also update the active dataset. User-uploaded eligible histories use exactly the same engines.

## Forecasting contract

An identified product needs at least 42 consecutive calendar days of complete, non-negative observed quantity at the end of usable history. A missing day remains unknown, never zero. Missing/negative quantities break continuity; returns need explicit business treatment upstream. Older disjoint observations are excluded and their count is reported. Use at most the final 1,095 consecutive days. Time is normalized by the existing data pipeline; forecasts begin after the last usable dataset observation, which may be historical.

Three real implementations run on the CPU using NumPy:

1. Weekly seasonal naive repeats the last observed week.
2. Trailing mean repeats the last 28 observed days' mean.
3. Ridge regression fits an intercept, a time trend scaled by 365, and six weekday indicators. Regularization is 0.1 except the intercept. Future negative predictions are clipped to zero.

Validation and test each contain `min(28, max(7, floor(n/5)))` consecutive days at the end. The rest is training. Each model predicts validation from training only. The model with lowest validation MAE is selected. For test evaluation, each model is refitted using train+validation, then predicts the untouched later test block. The selected model is finally refitted on all usable history to produce future estimates. No random split, future feature values, or test-driven model selection occurs. Test metrics are descriptive evidence for this one split, not proof of generalization.

MAE = mean absolute error; RMSE = square root of mean squared error; WAPE = sum absolute errors / sum absolute actuals × 100, or unavailable for zero total actual demand. The chart's shaded interval is forecast ±1.96 validation RMSE, clipped at zero below. It is explicitly **heuristic and uncalibrated**, with no multi-step uncertainty guarantee. These are lightweight portfolio models, not a final academic benchmark, XGBoost, random forest, or rolling cross-validation. Model outputs are recomputed deterministically from saved processed data; model registries and serialized training artifacts are not implemented.

## Inventory assumptions

Evaluate at most the first 200 identified products, with explicit excluded and unexamined counts. Each product needs the same usable demand history and a dated inventory snapshot. Daily mean demand is the selected model's next-30-day forecast divided by 30. Demand variability is sample standard deviation over the final 28 observed days. Lead time uses the last dated non-negative lead value no later than demand history; otherwise the visibly configurable fallback (default seven days). Lead times above 365 days are excluded.

Safety stock = inverse-normal service quantile × daily standard deviation × sqrt(lead days). Default service is 95%, configurable in the UI to 90/95/99%. Reorder point = mean daily demand × lead + safety stock. Target stock = mean daily demand × (lead + review days) + safety stock; review defaults to 14 days. At/below the point, recommended purchase = max(0, ceil(target − stock)); otherwise zero. Stock/safety/reorder values use dataset units, which must be compatible before summing. No incoming orders, reservations, MOQ, supplier variability, or carrying costs are inferred.

The latest snapshot's date must equal the final demand observation date before suggesting purchases. Misaligned snapshots are visibly flagged and purchase quantity is unavailable. A zero-stock/zero-demand series does not trigger a reorder. Results are indicative decision support, not automatic purchase orders or a claim of current stock availability.

## Scenarios and Copilot

Scenarios use complete quantity/revenue/unit-cost historical rows for the selected product or full dataset. Demand factor scales quantity and variable cost; price factor scales realized revenue; cost factor scales variable cost. Gross profit is scenario revenue minus scenario cost. Each slider ranges from −100% to +200%. Missing rows are excluded with explicit coverage. This is hypothetical proportional arithmetic, not learned elasticity or causal impact, and includes no operating-cost/tax/capacity effects.

Copilot supports dataset revenue/profit summaries, product net-quantity rankings, quality summaries, inventory risks (default assumptions), and a selected-product 30-day forecast. Unsupported questions receive an explanation and suggested supported questions. There is no code/SQL execution from text, arbitrary tool dispatch, conversational memory, or external call. `intelligence/providers.py` defines a minimal provider protocol with a deterministic implementation. A future explicitly configured Gemini adapter can implement it; no Gemini SDK/key/network fallback is installed.

## Exports and evidence

PDF/CSV summary reports are backend calculations over the full selected dataset, independent of Analytics filters. Forecast inclusion is optional; sparse datasets can still export summary-only reports. Inventory in reports uses the documented defaults, independent of transient Inventory UI settings. PDF embeds the exact official PNG logo and contains dataset checksum, synthetic provenance, quality, KPI coverage, top products, inventory assumptions, and optional forecast evaluation/daily preview. CSV includes executive totals, coverage, provenance, inventory assumptions/recommendations, and optional full 30-day forecast. Unsupported values stay unavailable; generated CSV strings receive formula escaping.

Only ReportLab (plus its Pillow/charset-normalizer dependencies) was added for runtime PDF generation. PDF body uses its bundled sans font; CJK text uses a standard CID fallback. Full international font rendering/accessibility across PDF viewers has not been audited. No cloud account is required.

Run `.venv/bin/python scripts/integration-evidence.py` for synthetic calculation evidence under `docs/integration` and a sample PDF under `output/pdf`. Run `node scripts/capture-integration.mjs` with local servers active for three focused screenshot checks. Tests and captures use temporary repositories or unique disposable local workspace keys and remove their own datasets.

Local persistence and Phase 2 file limits remain unchanged. Local workspace keys are not user authentication; production data routes remain disabled. External hosting, public-dataset academic validation, load testing, and real-business effectiveness remain unverified.
