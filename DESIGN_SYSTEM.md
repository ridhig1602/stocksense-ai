# StockSense AI — official design system

## Brand source of truth

The product owner's symbol is finalized. `apps/web/public/brand/logo.svg` is canonical: viewBox `0 0 100 85`, forecasting path `M15 65 L15 38 L34 49 L49 24 L67 35 L85 10`, 7-unit rounded stroke, five 4-unit-radius nodes, baseline `M15 76 H85`. Gradient endpoints, node positions, proportions, and colors must not change. The symbol contains no text. Never substitute an icon, redraw it, or introduce another logo in an animation.

`logo-light.svg` and `logo-dark.svg` currently retain the exact canonical source; neither needs a geometry adjustment. `favicon.svg` retains the same five-node symbol. `logo.png` is a transparent 1200 × 1020 derivative. Square application icons use a navy canvas with an undistorted inset symbol. Social assets are separate compositions containing the canonical symbol and separate text. Run `node scripts/brand-assets.mjs` to reproduce PNG/icons/social derivatives with the Sharp dependency already supplied by Next.js.

Use the reusable `Logo` component for inline SVG. It accepts `size`, `animated`, `label`, and `className`; its React `useId` gradient ID prevents collisions. Without a label it is decorative; linked brand marks must have a descriptive accessible link name. Use `Brand` for symbol plus separate Geist typography. Keep a clear space of at least one node diameter around the artwork; use about 28–40px for navigation and 120–160px for the intro. Do not stretch, rotate, recolor, or add a tile around the logo in normal navigation. Surface-backed application icons are the platform exception.

Placement now: intro, marketing navigation, sidebar/mobile rail, workspace loading/error/empty states, copilot previews and roadmap, both footers, favicon, application icons, README, and social metadata. Downloadable PDF reports use the canonical symbol as a separate image above the wordmark. Authentication is outside the local release scope.

## Color and surfaces

| Token / role | Official color | Usage |
| --- | --- | --- |
| Midnight navy | `#080D19` | Primary marketing canvas; sidebar |
| Deep slate | `#111827` | Raised dark surfaces |
| Electric indigo | `#6366F1` | Primary actions; logo gradient start |
| AI cyan | `#22D3EE` | Illustrative forecast; logo gradient end |
| Illuminated nodes | `#A5F3FC` | All five logo data nodes |
| Growth emerald | `#10B981` | Positive state accents |
| Cloud white | `#F8FAFC` | Dark-mode foreground / light canvas |

Shared CSS variables cover backgrounds, panels, text, muted text, borders, accents, radii, timing, and easing. Dark secondary text is `#95A2B9`; light secondary text is `#65738B`. Primary action backgrounds use supporting indigo `#5B5EE8` for white-label contrast; official indigo stays in the symbol and decorative accents. Light-mode cyan and emerald text use darker supporting colors (`#087E94`, `#087D57`) for readability. Logo colors are exempt from UI text adaptations and remain canonical.

Marketing defaults to dark; the workspace defaults to light. A user selection persists across both in localStorage. The root theme bootstrap prevents initial theme flash. Storage failures fall back safely. Theme transitions are restrained; the logo itself never changes identity.

## Typography and layout

Self-hosted Geist Variable from Fontsource, with system sans-serif fallback. No runtime Google Fonts call. The logo asset never includes the wordmark. Headings use moderate weights (550), slightly tightened tracking, and responsive sizes. Body copy is concise; small labels denote metadata, never core instructions.

Spacing is based on 4/8px increments. Marketing content is normally capped at 1160px; sections use 80–116px vertical spacing. Cards use 8–12px radii, fine borders, and limited shadows. Use asymmetric composition for storytelling; consistent grids for operational information. Focus uses a visible indigo ring. All controls must have useful labels and keyboard operation.

## Motion

Motion communicates sequence, state, or input. CSS/SVG handles this milestone; no animation framework or WebGL runtime is needed.

- Micro-interactions: 140–240ms, `cubic-bezier(.22,1,.36,1)`.
- Section reveal: 650ms, 18px translation, once on intersection; progressively enhanced content remains readable without the observer.
- Opening: 1.9s total, once per browser tab session, immediately skippable. Underlying content is mounted and interactive throughout. With reduced motion or unavailable session storage, omit it.
- Intro sequence: five canonical nodes fade in, canonical graph draws with normalized dash length, baseline appears, a short light dash follows the same path, separate wordmark/tagline appear, overlay fades. Final symbol has the exact canonical geometry and colors; the transient pulse disappears.
- Chart drawing is finite. No endless decorative particle, tilt, or parallax loops. Cursor spotlight uses CSS background coordinates and runs only for a mouse with normal motion preference.
- Reduced motion disables reveal transforms, transitions, chart drawing, intro, scroll progress, and shimmer. It does not hide content.

## Interaction and truthfulness

The landing demand/inventory, copilot-question, and use-case selectors are working product-vision previews. Every chart and example is explicitly illustrative or scripted. They are not training, forecasts, inventory computations, or access to business data. No marketing impact metrics, testimonials, or partnerships are claimed.

The workspace displays empty business KPIs until a processed dataset is selected; Phase 2 then displays computed statistics with provenance and coverage. Planned routes remain explicitly marked. Health status is real. Cmd/Ctrl+K opens a native modal dialog with keyboard arrows, Enter, Escape, search, focus containment, and restored trigger focus. Sidebar controls, route links, theme switching, and API recovery remain functional. Reusable loading and error boundaries use the official logo.

## Delivery constraints

Preserve the Next.js/FastAPI architecture. No paid services, cloud credentials, public deployment, or external services required for Phase 2. Before eventual public deployment, configure `NEXT_PUBLIC_SITE_URL` so social metadata uses the real origin; the default is local. The web manifest supplies icons and presentation metadata, not an offline service worker.

## Phase 2 operational surfaces

Data modules reuse the same tokens and typography. Upload, mapping, review, quality, and analytics are separate visible steps. KPI cards reveal once with restrained motion; reduced motion removes entrance effects and transitions. Quality rings show the actual documented score. Chart inspection is available by pointer and keyboard range input; table controls have accessible labels. Unknown metrics use an em dash or a field-specific explanation. Synthetic provenance remains visible beside the selected dataset. No ML or causal claims appear in historical analytics.

## Integrated decision-support surfaces

ML Laboratory and forecasting distinguish observed actuals (indigo), predictions (cyan), and explicitly heuristic error ranges. Every model metric is computed on chronological held-out data; synthetic provenance stays visible. Inventory exposes its applied assumptions and exclusions. Scenario results are labelled hypothetical. Business Copilot identifies itself as deterministic analytics, with no generative-model claim. Reports embed the exact official logo separately from the wordmark and include provenance/coverage. The unused Settings destination is hidden; every current navigation destination is functional.
