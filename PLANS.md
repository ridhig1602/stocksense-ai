# Accelerated portfolio roadmap

The 2026-11-30 accelerated-core instruction supersedes the extensive earlier phase plan. Preserve the working premium application and keep changes focused.

## Completed

- Universal CSV/XLSX data engineering, optional schema/mapping, validation/preprocessing, original preservation, local SQLite and export.
- Actual filtered business analytics and all nine functional portfolio pages.
- Shared four-model chronological pipeline: seasonal naive, Linear Regression, Random Forest, XGBoost; leakage-safe lag/rolling/calendar features, validation-only selection, independent test metrics and predictions.
- Product/aggregate forecasts through 90 days when history supports the horizon, persisted models/evidence, cache reuse/invalidation.
- Inventory risks, safety stock, reorder quantities, ABC revenue classification, slow-moving coverage, supplier lead assumptions and understandable recommendations.
- Financial scenarios plus hypothetical supplier delays and replenishment; deterministic Copilot; PDF/CSV reports; one-click demo.
- Actual synthetic evidence and focused tests. See PROJECT_STATUS.md for results and docs/accelerated-core.md for current methodology.

## Optional next work

1. Independently evaluate appropriate public datasets; investigate weak out-of-sample performance without selecting on the test set.
2. Longer-horizon evaluation/rolling validation and calibrated uncertainty if academic scope requires it.
3. Optional richer ABC visualizations and a training-history browser; current tables and downloadable evidence are functional.

No authentication, Supabase, email, external LLM, deployment, hyperparameter search, or complex infrastructure is required for this milestone. Do not begin those without a new request.

## Final release preparation — completed 2026-11-30

Local end-to-end release verified: 58 backend tests, 16 production-mode Chromium tests, typecheck/build, 40 page/viewport/theme checks. Six screenshots, four evaluation figures, actual CSV/JSON results, technical report, professional README/API guide and private deployment configuration are prepared. See PROJECT_STATUS.md and docs/verification.md. No remaining mandatory implementation milestone for the local release; the optional work above is future scope. Public deployment remains separately authorized and requires real authentication/isolation and persistent private storage.
