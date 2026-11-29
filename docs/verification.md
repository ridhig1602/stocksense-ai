# Phase 1 verification — 2026-11-28

Environment: macOS Apple Silicon, Node 24.3.0, npm 11.4.2, Python 3.13.2.

| Check | Observed result |
| --- | --- |
| `npm run test:api` | 5 passed in 0.46s; one upstream Starlette/httpx deprecation warning |
| `npm run build` | Production build passed using Webpack; landing prerendered and workspace dynamically rendered |
| `npm run typecheck` | Passed |
| `npm run test:e2e` | 3 Chromium tests passed in 9.6s, including real frontend/backend startup |
| npm install audit | 0 vulnerabilities reported at installation |

Browser coverage: landing → workspace → forecast roadmap; live API response; persistent dark theme across reload; failed backend request and successful retry; 390px mobile layout without horizontal overflow and navigable reports route.

Turbopack initially failed while binding an internal worker port in this environment, including an elevated retry. Webpack succeeded; development and build scripts now explicitly select Webpack. This changes the bundler, not the application architecture.

The backend test client emits an upstream deprecation notice recommending a future httpx2 migration. Current pinned dependencies pass all tests; revisit when upgrading the test stack.

No business-computation metrics are reported: those features do not exist yet. CI configuration is unexecuted remotely. Cloud hosting, Safari, Firefox, authentication, data security beyond the public infrastructure endpoint, and production load have not been verified.

The combined `npm run dev` command was also launched successfully, and the workspace showed the live API online state. Desktop screenshot visually inspected and saved as `docs/phase-1-workspace.png` for capstone evidence.

Final launcher uses direct child processes instead of intermediate npm wrappers. Both HTTP services returned success and both ports stopped accepting connections after SIGTERM in the lifecycle smoke check.

# Phase 1.5 verification — 2026-11-29

- `npm run test:api`: 5 passed in 0.18s; the existing Starlette/httpx warning remains.
- `npm run test:e2e`: 10 Chromium tests passed in 15.9s. The original 3 shell tests remain passing.
- `npm run build`: final production Webpack build passed; public shell routes are statically enumerated.
- `npm run typecheck`: passed.
- `node scripts/capture-design.mjs`: 14 screenshots, zero browser page errors. Viewports: 1440×1000, 768×1024, 390×844, plus the browser suite's standard desktop size.

New browser coverage checks logo path/viewBox/five-node count, unique SVG gradients and public assets; automatic intro dismissal, skip, session persistence and reduced-motion bypass; preview horizon/inventory/copilot/use-case controls; theme change; command-palette arrows/Enter/Escape/search/no-results/focus restoration; responsive navigation, sidebar collapse and loading state; genuine HTTP 404 for an invalid workspace path.

Issues found and fixed during verification:
- The previous local preview process group was suspended and holding its ports; it was terminated and the project preview restarted.
- React Strict Mode replay cleared the intro timer while the session flag prevented rescheduling. A mount-local eligibility ref now allows proper effect rescheduling; the automatic-dismiss regression test passes.
- Short desktop windows could place the collapse control below the viewport. Sidebar navigation now scrolls within available space and the optional foundation card is omitted on short screens.
- A streaming loading boundary could turn an unknown URL into a 200 with a not-found body. Enumerating the known public shell routes preserves an actual 404 response.
- Screenshot review corrected bento-grid gaps and mobile preview heading specificity; theme screenshots wait for transitions to settle.
- Light-theme forecast line and primary action colors use darker supporting colors for readability; canonical logo colors are unchanged.

## Screenshot index

All files are in `docs/screenshots/`:

- `intro.png`
- `landing-desktop-dark.png`, `landing-desktop-light.png`
- `landing-full-dark.png`, `landing-bento-dark.png`
- `landing-mobile-dark.png`, `landing-mobile-hero.png`, `landing-tablet-dark.png`
- `workspace-desktop-dark.png`, `workspace-desktop-light.png`, `workspace-mobile-light.png`
- `command-palette.png`
- `workspace-api-error.png`, `workspace-api-loading.png`

No real forecasting/financial results, public deployment, external CI result, formal accessibility certification, or performance benchmark is claimed. Safari and Firefox remain untested. Screenshots are evidence of the local UI, not completed business-data features.

Final production-mode smoke check also passed: built frontend and API both started, unknown workspace URL returned HTTP 404, and the 14 screenshots were regenerated against `next start` with zero browser page errors. Temporary verification servers were shut down afterward. Final screenshot inspection confirmed the corrected bento packing and compact mobile preview heading.


## Phase 2 — 2026-11-29

Final local verification on macOS / Node 24.3 / Python 3.13:

| Check | Observed result |
| --- | --- |
| `npm run test:api` | 42 passed, 0.80 seconds; one upstream Starlette/httpx TestClient deprecation warning |
| `npm run test:e2e` | 14 Chromium tests passed, 17.2 seconds; includes all 10 Phase 1/1.5 checks |
| `npm run typecheck` | Passed |
| `npm run build` | Passed, Webpack production build, 12 static pages generated |
| `node scripts/capture-phase2.mjs` | 17 screenshots, no browser page/console errors, no horizontal viewport overflow |
| `.venv/bin/python scripts/phase2-evidence.py` | Reproduced 2,190 synthetic records, quality score 100, six products, computed statistics saved |

The browser tests cover a separate business CSV with manual date mapping and USD/order preferences, quality review, processing, search, download, actual metric assertions, category filtering, reload persistence, and overview integration. Other flows verify the synthetic demo and chart controls, mobile light/dark behavior, stock-only missing-field gates, malformed-file recovery, and data/schema-service retry. API tests additionally exercise XLSX sheets/formulas, varied schemas and column aliases, UTF-16 and non-comma CSV, malformed/empty/oversized inputs, date ambiguity, invalid numerics, duplicates, outliers, signed values, original-byte/hash preservation, formula-safe generated exports, local ownership isolation, persistence reopening, and disabled production data routes.

During verification, one test selector matched both the custom error and Next's route announcer; it was narrowed to the application error. Screenshot review found wrapped mobile currency totals and they were corrected. Re-mapping was corrected to reopen the saved XLSX sheet; inventory capabilities now require product identity. Final checks above include those refinements. Source folders named `data` are included in Git; only root `/data/` is ignored.

Visual evidence: `docs/screenshots/phase-2/` contains desktop/mobile quality and analytics in both themes, desktop/mobile mapping, validation, seasonal patterns, and mobile detail views. `capture-report.json` records the capture inventory. Reviewed desktop light analytics, desktop dark quality, desktop mapping, mobile light quality, and mobile dark/light analytics, including readable metric details. The official logo and Phase 1.5 experience remain covered by the regression suite.

Academic evidence: `docs/phase-2/provenance.json`, `preprocessing.json`, and `statistics.json`; generation assumptions and calculation methodology are in `docs/data-engineering.md`. Synthetic totals: revenue 1,524,564 currency units, quantity 38,916, gross profit 655,562.52 (43% margin on complete rows), 80 synthetic customer identifiers. These are reproducible demonstration statistics, not real company findings, forecasting metrics, or proven business impact.

Not verified: remote CI, Firefox/Safari, formal screen-reader audit, load testing, public deployment, production authentication/RLS. Local workspace keys do not provide account authentication. No ML models trained and no academic training dataset finalized.

## Complete product integration — 2026-11-30

- Backend: 50 tests passed (1.52s), one upstream Starlette/httpx deprecation warning.
- Chromium: 16 tests passed (18.4s). Includes all existing behavior (updated navigation assertions for implemented pages) and complete recruiter-demo/independent-upload integrations. PDF signature and CSV filenames checked from actual browser downloads. One initial test used an unsupported assertion helper; it was corrected before the final passing run.
- TypeScript: passed. One final production Webpack build passed, generating 12 pages. Final copy and busy-control guards passed the build/type check.
- Three focused screenshots and no browser page/console errors or horizontal overflow; desktop light/dark and mobile dark inspected in `docs/screenshots/integration`. Additional mobile routes checked without excessive screenshot generation.
- Final generated three-page PDF rendered via Poppler and every page visually inspected: no clipping, correct official logo, separate wordmark, clear computed values/coverage/assumptions. Local Fontconfig configuration was supplied for rendering; report body embeds a bundled sans font.
- Synthetic forecast/inventory evidence in `docs/integration/calculations.json`, reproducible with `scripts/integration-evidence.py`. Sample PDF under `output/pdf`. No real-world impact or academic-model-performance claim is made.
- Methodology, supported model types, chronological selection/test separation, inventory formulas, scenario assumptions, provider interface and remaining limits: `docs/integration-methodology.md`.
- Public hosting, authentication, external LLMs, stronger model families, final academic data selection and load/accessibility audits were not implemented or claimed.

## Accelerated core — 2026-11-30

- Focused intelligence tests: 8 passed; new core tests: 6 passed. Added evidence for actual four-model estimators, recursive past-only features, metric edge cases, validation/test separation, horizon reuse, persistence across repository recreation, artifact loading, invalidation/deletion, aggregate forecasting, ABC, slow-moving stock and supply arithmetic.
- One full backend verification: 56 passed in 3.93s. SQLite connections previously relied on garbage collection; ResourceWarnings exposed this. Repository connections now explicitly close. The 51 affected data/intelligence/core tests then passed in 3.83s with only the existing Starlette/httpx deprecation warning. Five unchanged health tests passed in the full run.
- Two targeted Chromium integration tests passed in 15.6s (including aggregate scope and supply-scenario controls); TypeScript and one production build passed. No full browser regression or new screenshot review claimed for this efficiency-focused backend milestone.
- Required sklearn/XGBoost/joblib dependencies pinned; macOS libomp installed and working. No paid APIs, remote datasets, hyperparameter search or cloud infrastructure.
- `scripts/core-evidence.py` produced real synthetic metrics, preprocessing, EDA, all four models' validation/test predictions, 90-day forecasts, inventory and supply scenarios in `docs/core-evidence/`. Model artifacts persist locally in ignored `data/core-evidence/catalog.sqlite3`.
- Validation-selected P001 Random Forest: test MAE 3.2321, RMSE 3.8493, R² -0.3825, MAPE 32.8961% (28/28 nonzero observations).
- Validation-selected aggregate XGBoost: test MAE 9.1218, RMSE 11.9000, R² 0.0343, MAPE 9.0139% (28/28 nonzero observations).
- The negative product R² is retained, not tuned away using test results. No real-world generalization, strong accuracy, or independently verified 60/90-day accuracy is claimed. Current methodology: `docs/accelerated-core.md`; earlier three-model evidence is historical.

## Final local release — 2026-11-30

- Full backend suite: **58 passed in 3.45s**. One upstream Starlette TestClient/httpx deprecation warning; no failures. Includes two new regressions for oversized requests without Content-Length and cold-report forecast/inventory consistency.
- TypeScript: `npm run typecheck` passed.
- Production frontend: `npm run build` passed; 12 static pages. Production-mode Chromium regression: **16 passed** (`STOCKSENSE_E2E_PRODUCTION=1 npm run test:e2e`). Full suite covers branding/theme/navigation/data workflows plus the complete demo and an independent uploaded dataset. Aggregate forecast response-to-KPI and all four model names are explicitly asserted.
- Fixed report initialization order: selected-product forecast is computed/reused before inventory, so report demand sources do not depend on whether the user already opened Forecasting.
- Added bounded ASGI request buffering before multipart parsing, including streamed/chunked requests. The 10 MiB file cap and limited multipart overhead remain. Existing production-route guard, local ownership and ingestion protections continue to pass. This is targeted regression verification, not a formal security audit.
- Removed the obsolete Data Studio promise that authentication would arrive in a numbered phase; the interface now states that workspace keys are not account authentication. Production build refreshed after this copy correction; the 40-combination layout check was repeated on that final build. The 16-test functional suite preceded this text-only correction.
- Production-server layout check: **40 combinations passed** (landing + nine workspace pages × desktop 1440×1000 / mobile 390×844 × light/dark); no document-level horizontal overflow and no page exceptions. Six synthetic-only screenshots retained in `docs/submission/screenshots/`. The capture script creates and cleans up its own isolated demo workspace. Machine-readable check: `docs/submission/results/layout-verification.json`.
- Visually inspected the six screenshots, four scientific figures and all three pages of `docs/submission/results/sample-business-report.pdf`. No clipped text or overlapping report content found. Wide workspace data tables intentionally scroll inside their containers.
- Current synthetic artifacts regenerated from persisted four-model runs, without test-driven tuning: eight model comparisons, 448 validation/test actual-predicted rows, 180 daily future predictions, eight horizon totals; four PNG/SVG figures. Checksums in `docs/submission/evidence-manifest.json`.
- `docker compose config --quiet` passed. Dockerfiles/Compose are private deployment preparation only; image builds, container runtime, Linux startup and remote CI were not exercised. No public deployment/push/billing action occurred.
- Platform: native macOS ARM, Node 24.3, Python 3.13; locally installed OpenMP for XGBoost. Runtime lockfiles retained; optional Matplotlib authoring environment has its own `scripts/requirements-evidence.lock`.

Release limitations: synthetic evaluation only; weak P001 R² (-0.3825), aggregate R² 0.0343; independent test windows at most 28 days; heuristic forecast bands; local SQLite/private files and unauthenticated workspace keys; no load testing, exhaustive accessibility audit or real-world outcome validation. Final README, `docs/API.md`, `docs/submission/TECHNICAL_REPORT.md`, deployment notes and PROJECT_STATUS describe the same scope.
