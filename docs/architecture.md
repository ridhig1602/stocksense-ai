# Phase 1 architecture decisions

- Use npm workspaces rather than an additional monorepo build framework. There is one web app and one Python service.
- Use Next.js App Router, React, Tailwind CSS v4, Lucide, and a local shadcn-compatible Button based on Radix Slot and CVA. Keep visual tokens in one stylesheet. System fonts avoid a build-time external font dependency.
- Use a versioned FastAPI health endpoint with a typed Pydantic response. Explicit CORS origins and loopback binding keep the local defaults narrow.
- Frontend status validates the health response; a five-second timeout yields an actionable unavailable state and retry button. This checks API reachability, not database readiness.
- Python uses an isolated root virtual environment and a frozen requirements lock; npm uses exact direct versions and its workspace lockfile.
- The development preview is public on the local machine and contains no private data or simulated business results. Authentication is intentionally deferred to Phase 6.
- Future feature routes are navigable roadmap pages, not disconnected forms. Invalid module paths produce a 404.
- Avoid installing unused ML, storage, charting, or LLM dependencies in Phase 1. Cloud credentials are unnecessary at this milestone.
- No Docker orchestration is necessary for two credential-free local processes yet. Deployment preparation is Phase 9.
- Use explicit Webpack mode for Next.js dev/build: Turbopack's internal worker port was restricted in this execution environment; Webpack passed the production build.

## Phase 1.5 additions

- Canonical logo SVG plus a useId-based inline React component; raster derivatives use Next.js's existing Sharp dependency.
- Geist Variable is self-hosted. CSS/SVG motion and a single IntersectionObserver avoid an additional animation or 3D runtime.
- Marketing preview controls operate on explicitly illustrative visual states; they never call model, inventory, or LLM endpoints.
- Native dialog supplies command-palette modal behavior; centralized navigation metadata powers the shell and search.
- Static enumeration of the currently public workspace routes keeps invalid paths at HTTP 404 despite the loading boundary. Revisit for authenticated dynamic routes in Phase 6.
- Root theme bootstrap avoids a theme flash; user preference persists, with route-specific defaults and graceful handling of unavailable browser storage.

## Phase 2 additions

- Universal data contracts live in `apps/api/app/data/schema.py`; no industry-specific validation or fixed category taxonomy. Dataset-controlled currency, units, and date conventions are stored with each processed result.
- Parsing, preprocessing, analytics, demo generation, and repository adapters are separate modules. Pandas/NumPy implement deterministic computations; OpenPyXL reads bounded XLSX files; python-multipart handles file uploads. No ML or LLM dependency is installed.
- Local SQLite persists ownership-scoped metadata/results; private local files preserve originals. Browser workspace keys isolate ordinary local workspaces but are not production identity. Production data routes are explicitly disabled until Phase 6. CORS does not replace authentication.
- The repository boundary is suitable for replacement by PostgreSQL/Supabase repositories and object storage; migration, RLS, and authentication are not yet implemented.
- Data and analytics views are loaded as separate frontend modules. Reusable SVG charts, quality indicators, filters, and tables use the established tokens and reduced-motion rules. Dataset selection persists across data, analytics, and overview routes.
- Capability gates depend on co-occurring usable values. Inventory aggregation additionally requires product identity. The API returns coverage alongside totals. Missing financial inputs are never invented.
- Root `/data/` alone is Git-ignored. Source folders named `data` must remain tracked. All tests use temporary repositories or unique disposable workspace keys.

## Complete local integration

- `apps/api/app/intelligence` separates deterministic forecasting/inventory/scenario functions, a small Copilot provider protocol, PDF report composition, and REST routes. It reads owned processed datasets through the existing repository; no second storage or authorization system was added.
- Forecast models use NumPy, chronological validation-only selection and held-out test evaluation. New endpoints remain under `/api/v1/data/datasets/{id}` and inherit local ownership checks and production disablement.
- The frontend loads a reusable decision-support module for Laboratory, Forecasting, Inventory, Scenarios, Copilot and Reports. Existing cards/tables/filters are reused. Demo loading shares selected-dataset events with the data catalogue and dashboard.
- ReportLab generates backend PDF bytes and uses the canonical public PNG logo. Browser downloads attach the existing local workspace key. PDF/CSV summaries state their fixed report assumptions and dataset scope.
- No generative API, Supabase, user authentication, email, multi-tenancy, background workers or cloud hosting were introduced. See docs/integration-methodology.md for the actual local scope.
