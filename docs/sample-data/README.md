# Upload samples

These files are deterministic synthetic examples for testing Data Studio. They are not real business records.

- `upload-demo.csv` — 140 rows using common alternative column names.
- `upload-demo.xlsx` — the same rows in an Excel worksheet named `Sales history`.

Generate them again from the repository root with:

```sh
.venv/bin/python scripts/generate-upload-samples.py
```

Upload either file in Data Studio, review the suggested mapping, click **Validate & review**, then **Confirm & process**. The sample includes dates, product IDs, demand, revenue, stock and supplier lead time, so analytics, forecasting and inventory capabilities can be exercised.
