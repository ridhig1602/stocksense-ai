# Samsung Innovation Campus submission evidence

This folder contains factual technical source material for the institution's submission template. All included business records/results are synthetic, with seed 20261129. No real-world validation is claimed.

- [Technical report](TECHNICAL_REPORT.md): abstract, problem, objectives, architecture, stack, data/preprocessing, EDA, ML evaluation, forecasts, inventory, functionality, testing, limitations and future scope.
- `figures/`: four scientific figures, each PNG and SVG: monthly EDA, four-model comparison, held-out actual/predicted, 90-day forecasts. SVG is suitable for scalable report insertion.
- `tables/`: eight model comparisons, 448 actual/predicted rows, 180 future daily forecasts and eight horizon totals, as CSV.
- `results/`: preprocessing, EDA, forecast/model evidence, inventory, supply scenario and provenance JSON; a three-page synthetic business-summary PDF; release layout verification JSON, saved backend/typecheck/build output and browser-suite status.
- `screenshots/`: six production-frontend captures: dark landing, light Data Studio, light analytics, dark laboratory, dark forecasting and light mobile inventory.
- `evidence-manifest.json`: SHA-256 hashes of generated numerical/figure/table/PDF artifacts. Screenshot verification is recorded separately in `results/layout-verification.json`.

## Reproduce numerical evidence

Install runtime dependencies following the root README, then:

```sh
.venv/bin/python scripts/core-evidence.py
```

This creates/reuses locally persisted synthetic models under Git-ignored `data/core-evidence/` and refreshes `docs/core-evidence/`. It never reads user-uploaded business datasets. Forecasts reuse saved model runs where their fingerprint matches.

To generate the submission figures, tables, copied JSON and sample PDF, install the optional authoring environment (not required to run the application):

```sh
.venv/bin/python -m pip install -r scripts/requirements-evidence.lock
.venv/bin/python scripts/submission-evidence.py
```

Matplotlib is included only in the optional authoring lock. Figures use existing genuine evaluation outputs; rendering does not retrain models. The PDF uses the same business-report service as the application.

## Reproduce screenshots/layout checks

Run a local production frontend and local API as described in the root README. With Chromium installed (`npx playwright install chromium`):

```sh
node scripts/capture-release.mjs
```

The script creates a separate temporary workspace key, loads a synthetic demo, checks ten routes in two viewports and two themes, saves only six screenshots and removes its own demonstration datasets afterwards. It does not touch other workspaces. Screenshot paths are stable; timestamps and model-library changes can alter checksums on later regeneration.

Current four-model results supersede older historical evidence elsewhere in `docs/`. Use this folder and `docs/accelerated-core.md` for the final submission. The standalone business-summary PDF is an application export, not a replacement for the full technical report.
