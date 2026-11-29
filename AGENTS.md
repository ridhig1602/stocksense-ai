# StockSense AI development conventions

- Read PROJECT_STATUS.md and PLANS.md before continuing. PRODUCT_SPEC.md is the full product-owner specification.
- Universal inventory, sales, and demand analytics for businesses across industries; never stock market trading. Industry, currency, units, product taxonomy, and date conventions must remain configurable.
- Work milestone by milestone; keep the application runnable. The integrated local application implements ingestion, historical analytics, four bounded forecasting models (seasonal naive, Linear Regression, Random Forest, XGBoost), inventory decision support, scenarios, deterministic Copilot, and PDF/CSV reports. Read docs/accelerated-core.md for current model scope, persisted artifacts, and assumptions.
- Monorepo: apps/web (Next.js App Router, TypeScript), apps/api (FastAPI, Python). Root npm scripts orchestrate local development. Python dependencies live in root .venv.
- Default local loopback ports: frontend 3000, API 8000. Use public /api/v1/health only for infrastructure status.
- Use explicit implemented/planned labels; no fabricated data, metrics, tests, or impact claims.
- Preserve chronological evaluation, prevent future leakage, select models on validation only. Mark synthetic data and assumptions explicitly.
- Keep credentials out of source and conversation. Never publicly deploy, push, purchase, or enable billing without explicit permission.
- Phase 2 explicitly authorizes local file ingestion. Workspace keys provide local separation, not account authentication. Do not publicly expose local data APIs; production data routes remain disabled until authentication and business isolation are tested.
- Keep exact dependency manifests and lockfiles in sync. Add libraries only when their milestone needs them.
- Run relevant API/browser tests and production build at milestones. Update PROJECT_STATUS.md and docs/verification.md with actual outcomes.
- Shared UI primitives live in apps/web/src/components/ui, using shadcn-compatible Radix/CVA conventions.

- Read DESIGN_SYSTEM.md for UI changes. The owner-supplied five-node logo is canonical; never redesign it. Use Logo/Brand components (unique SVG IDs) and preserve all symbol geometry and colors.
- Phase 1.5 marketing examples are labelled illustrations, not business computations. Preserve reduced-motion and keyboard behavior.
