# Local API guide

Base URL: `http://127.0.0.1:8000`. Interactive request/response schemas: `/docs`; machine-readable specification: `/openapi.json`. Start with `npm run dev` from the repository root.

`GET /api/v1/health` is public infrastructure status only. Data endpoints below are under `/api/v1/data`; they are deliberately disabled with HTTP 503 when `STOCKSENSE_ENVIRONMENT=production`.

## Local workspace separation

Except `/schema` and `/sample`, data calls require `X-Workspace-Key`: a 32–64-character lowercase hexadecimal local key. The browser creates/stores its key locally; the server hashes it to separate datasets. This is **not account authentication**. Possession of the key grants access to that workspace. Keep the API on loopback; do not publish keys or business datasets. Dataset IDs from a different workspace return 404.

## Dataset lifecycle

| Method / path under `/api/v1/data` | Purpose |
| --- | --- |
| `GET /schema` | Canonical optional fields and recognized aliases |
| `GET /sample` | Reproducible synthetic CSV download |
| `POST /demo` | Create and immediately process a synthetic demo; returns dataset ID and provenance |
| `POST /upload` | Multipart `file` containing CSV/XLSX; saves original and returns preview/mapping suggestions |
| `GET /datasets` | List the current workspace's datasets |
| `GET /datasets/{id}/preview` | Preview original; optional `sheet` selects XLSX worksheet |
| `POST /datasets/{id}/validate` | Preview preprocessing/quality without replacing the saved processed dataset |
| `POST /datasets/{id}/process` | Save preprocessing result and invalidate earlier model runs |
| `GET /datasets/{id}` | Metadata, saved summary, options and capabilities |
| `GET /datasets/{id}/records` | Paginated processed rows; `search`, `sort`, `descending` |
| `GET /datasets/{id}/issues` | Paginated issues; optional `kind` |
| `GET /datasets/{id}/export` | `kind=processed`, `original`, `excluded`, `issues` or `summary` |
| `DELETE /datasets/{id}` | Delete this dataset, its originals and model evidence (204) |

Validation/processing bodies share the `ProcessOptions` schema. `mapping` maps canonical field IDs to original column names, for example:

```json
{
  "mapping": {"date":"Date", "product_id":"SKU", "quantity":"Quantity"},
  "currency":"INR", "unit":"units", "date_format":"iso",
  "number_format":"decimal_dot", "remove_duplicates":false,
  "quarantine_invalid":true, "derive_revenue":true
}
```

At least one measure (quantity, revenue or inventory) is required. Other fields unlock capabilities. Currency/units label values; they do not convert them. Refer to `/docs` for all allowed enums and limits. CSV/XLSX files are bounded to 10 MiB, 50,000 rows, 100 columns and one million cells; streamed request bodies are also bounded before multipart parsing, with limited multipart overhead. XLSX expansion is separately bounded. Optional missing values remain unavailable; derivation is explicit and requires its source operands.

## Intelligence endpoints

Paths below are relative to `/api/v1/data/datasets/{id}` and require processed records.

| Method / suffix | Parameters / behavior |
| --- | --- |
| `GET /analytics` | `start`, `end` ISO dates; `product`, `category`; `grain=daily\|weekly\|monthly` |
| `GET /intelligence` | Eligible products, aggregate support, units, suggested questions |
| `GET /forecast` | `scope=product` with `product`, or `scope=aggregate`; `horizon=1..90` |
| `GET /model-evidence` | Same forecast parameters; downloadable JSON comparisons, predictions, metadata, forecasts |
| `GET /inventory` | `service=.5.. .999`, `lead=0..365`, `review=1..90`, `slow_days=7..730` |
| `POST /scenario` | Optional `product`; `demand_pct`, `price_pct`, `cost_pct` each -100..200 |
| `POST /supply-scenario` | Required `product`; `demand_pct`, `delay_days`, `replenishment_qty`, `lead`, `review` |
| `POST /copilot` | `question` (1–500 characters), optional `product`; supported deterministic intents only |
| `GET /report` | `format=pdf\|csv`, optional `product` for a 30-day product forecast |

The first forecast/model-evidence request trains synchronously and saves the bounded four-model pipeline. These GET requests therefore populate a local cache; they are not purely computationally free reads. Later horizons reuse the persisted run. Reports with a selected eligible product can also initialize that run. Inventory alone uses an existing matching run or historical trailing mean, avoiding implicit catalogue-wide training. There is no background queue or public training-job endpoint.

Forecasting requires at least 42 consecutive usable daily observations and at least as many observations as horizon days. Missing dates are not filled with zeros. Aggregate quantities require compatible units. Model comparisons use validation MAE for selection and preserve independent test metrics. Heuristic bands are not calibrated confidence guarantees.

## Minimal local demo request

Generate a private key in your shell and reuse it locally:

```sh
workspace_key=$(python3 -c 'import secrets; print(secrets.token_hex(16))')
curl -sS -X POST http://127.0.0.1:8000/api/v1/data/demo \
  -H "X-Workspace-Key: $workspace_key"
```

Use the response's `dataset.id` in subsequent paths, for example `/datasets/{id}/forecast?product=P001&horizon=30`. Do not commit a key, response containing private uploads, or local `data/` storage. The UI provides the same workflow without shell commands.

## Errors and boundaries

Validation errors use 422 with a detail message/schema errors. Unprocessed-data operations can return 409 or a descriptive 422, depending on the endpoint. Unknown/inaccessible datasets return 404; oversized request bodies return 413 (parser-level file validation uses 422); local storage-capacity conditions return descriptive errors; production-disabled data routes return 503. API clients should present the response detail rather than manufacture missing business values. CORS allowlisting is not authorization.

Full formulas and limitations: [accelerated methodology](accelerated-core.md). Public deployment boundaries: [deployment notes](../deploy/README.md).
