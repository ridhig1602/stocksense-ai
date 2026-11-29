# Phase 2 data contract and methodology

StockSense AI adapts to datasets from any industry. Categories, customer identifiers, products, geographic labels, currencies, and quantity units belong to the dataset. No company, geography, or sector is required. The bundled demo is an independent synthetic example, not a required schema or final training dataset.

## Ingestion and mapping

CSV supports comma, semicolon, tab, or pipe delimiters, UTF-8 (optional BOM) and UTF-16 with BOM. XLSX supports sheet selection and native date values. Formula cells are rejected: export values-only first. Encrypted, legacy XLS, macro-enabled, corrupt and empty files are unsupported. First row contains distinct column names; missing header cells receive explicit names. Quoted CSV records are supported. Source row numbers identify logical records (a multiline CSV record may span several physical lines).

Limits: 10 MiB uploaded file, 50,000 data records, 100 columns, 1,000,000 cells, 10,000 characters per cell, 200 per header. XLSX expansion is bounded to 50 MiB and 2,000 archive members. Formatted unused worksheet cells can exceed dimensions; export a smaller sheet as CSV. Maximum 50 datasets per local workspace, 64 MiB serialized processed result, and conservative 512 MiB local storage budget. Parsing and processing are in memory; this is a bounded local release, not a large-file ingestion service.

Header detection uses normalized names and documented aliases from `apps/api/app/data/schema.py`. Preview type hints inspect up to 100 values; these are suggestions, never authoritative conversions. The user confirms or corrects mapping. Each source column can map once. At least one measure (quantity, revenue, inventory) must be mapped. All other fields are optional:

| Canonical field | Meaning / enables |
| --- | --- |
| date | Transaction or snapshot date; time-based aggregation |
| product_id, product_name | Dataset-defined identifiers and labels; product analysis |
| category | Dataset-defined grouping |
| quantity | Signed sales quantity; demand when dates exist |
| unit_price | Selling price per unit; optional revenue derivation with quantity |
| revenue | Reported signed revenue |
| unit_cost | Unit purchase/production cost; gross profit with revenue and quantity |
| inventory | Signed stock snapshot; latest per identified product |
| lead_time | Non-negative supplier lead time in days; preserved for Phase 4 |
| customer_id, region | Dataset-defined customer/geographic identifiers |
| discount | Source numeric units preserved; never assumed fraction or amount |
| promotion | Boolean yes/no, true/false, on/off, 1/0 |
| custom__{original column} | Unmapped attributes preserved without semantic inference |

Currency is a configurable three-letter label (default INR), not an exchange-rate conversion. Use one currency and compatible quantity units per dataset. Date formats: ISO, explicit day/month first, Excel serial, or auto that rejects ambiguous numeric dates. Dates retain the source calendar date; timestamps are not shifted between time zones. Supported years: 1900–2200. Numeric styles support decimal dot/comma and validated thousands grouping including Indian grouping; magnitudes above 10^15 and nonfinite numbers are rejected. Percentage symbols are stripped but numbers are **not** divided by 100; discount units remain source-defined. Text identifiers retain leading zeroes and values such as `NA`.

## Explicit preprocessing

Original bytes are retained unchanged with SHA-256. Normalized records, excluded records, options, and diagnostics are persisted separately. Mapping trims text and normalizes selected date/numeric/boolean fields. Blank or recognized missing markers in typed fields become null. There is no zero, mean, forward-fill, or financial imputation. Missing optional fields disable dependent calculations. Optional invalid price/cost/lead values become null with warnings; invalid dates or measures mark rows invalid. A row with no usable measure is invalid.

Exact duplicates compare source records, not inferred business keys. They are flagged and retained by default because repeated transactions may be legitimate. Duplicate removal is an explicit option. Invalid-row quarantine defaults on, is reviewable, and preserves excluded records for export. It can be disabled; normalized nulls remain null. Missing date alone is not invalid, but excludes that record from time-based analyses. Signed quantities/revenue/inventory are retained and flagged as possible returns, credits, or backorders.

Optional revenue derivation is explicitly shown and can be disabled. It computes missing revenue only when quantity and unit price exist; it never overwrites reported revenue. Differences from quantity × price are flagged with tolerance (absolute .02 or relative .001), because discounts/taxes/returns may explain them. IQR outliers require at least eight valid mapped numeric observations and positive IQR. Values beyond Q1−1.5×IQR or Q3+1.5×IQR are flagged and retained. There is no outlier deletion or invented ML interpretation.

Quality score = 100 × (0.50 × valid-row ratio + 0.30 × mapped-field completeness before derivation + 0.20 × exact-source uniqueness). Scores describe inputs, not model performance or readiness. All numerators, source-row diagnostics and cleaning actions are inspectable. Changing mapping/options recomputes from the original, not previously cleaned data. Saving replaces that dataset's processed snapshot; export a summary before changing it if you need version history.

## Computed EDA

All values derive from processed records and active filters. Available-case sums preserve entirely unknown totals as null. Daily, calendar-week (Monday–Sunday) and calendar-month trends use observed periods; absent dates are not zero-sales days. Growth compares the latest adjacent periods whose calendar bounds lie within observed date coverage, only with positive prior total. Coverage does not prove the source captured every transaction. Demand variability uses observed daily totals and sample standard deviation; CV requires positive mean. Month/weekday heatmaps show average observed daily quantity and sample counts.

Product/category ranking uses revenue when present, otherwise quantity, otherwise record counts. Null measures sort last. Slow movers use lowest recorded net quantities; returns can affect rank. Gross profit = revenue − quantity × unit cost, restricted to complete rows; gross margin uses revenue from exactly those rows. No operating costs or missing unit costs are invented. Promotion comparisons are mean quantity per row, not causal lift. Pearson correlations require at least three complete pairs and nonconstant fields; derived revenue creates mechanical associations. Customer counts are identifiers, and activity counts are source rows, not distinct orders.

Inventory is the latest observed snapshot per product within filters, using the last source row to break date ties; undated records use source order. Historical inventory totals include only products observed during each period, without forward filling. Product identity is required to avoid summing transaction-level repeats. Values use only snapshots with unit cost. Mixed unit totals and changes in observed product coverage require business interpretation.

API filters support exact product/category and inclusive date ranges. UI selectors show up to 1,000 identifiers; tables show up to 500 groups, while aggregates use all matching records. Processed-row search/pagination covers the full dataset. Time series are limited to 1,500 observed periods; shorten date range or select coarser aggregation. Charts support pointer and keyboard inspection; data tables offer search, sorting, and pagination. Insights are deterministic statements of these calculations, without a generative API or forecasts.

## Persistence and API boundary

`app/data/repository.py` separates persistence from parsing, preprocessing, and analytics. SQLite stores metadata/results; random identifiers name private original files in root `/data` (Git-ignored). Optional `STOCKSENSE_DATA_DIR` relocates storage. Local file permissions are restricted. Deletes remove originals and results and compact SQLite. Schema evolution, migrations, concurrency quotas, background processing, encryption at rest, and production recovery remain future work.

A random browser-local workspace key is hashed for ownership queries. Cross-workspace dataset access returns 404, but this is **not user authentication**: anyone with the key can access that workspace. Clearing browser storage loses its key; orphaned local files require deliberate local administration. Keep the API bound to loopback. Data routes return 503 when `STOCKSENSE_ENVIRONMENT=production`. Public/cloud deployment awaits Phase 6 identity and business isolation. CORS restricts browser origins but is not authentication. No external accounts or API keys are required.

REST prefix `/api/v1/data`: schema, sample, datasets, upload, demo; dataset-specific preview, validate, process, detail, issues, records, analytics, export, delete. Swagger documents parameters. Saved exports include processed CSV, excluded CSV, issues CSV, original bytes, and preprocessing JSON. Computed statistics export from analytics includes active filters and synthetic provenance. Formula-like string cells in generated CSVs are escaped; untouched originals remain unchanged. PDF/Excel business reporting is a later phase.

## Reproducible academic evidence

Run `.venv/bin/python scripts/phase2-evidence.py` for `docs/phase-2/{provenance,preprocessing,statistics}.json`. Generator `apps/api/app/data/demo.py` uses seed 20261129, six generic products, three illustrative categories, 365 days in 2025, and 2,190 synthetic rows. It creates no real company/customer data. It intentionally includes seasonal/weekend/promotional structure; these patterns are generator assumptions, not discovered real-world effects. The code generates the dataset independently of application UI and persistence.

Run `node scripts/capture-phase2.mjs` with both local services running to reproduce screenshots. It creates and removes its own temporary synthetic workspace. No screenshots contain private business data. Phase 3 will independently evaluate suitable public datasets; no forecasting models or academic evaluation dataset have been finalized here.
