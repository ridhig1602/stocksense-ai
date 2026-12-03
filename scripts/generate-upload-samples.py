"""Create deterministic CSV/XLSX files for demonstrating the upload workflow."""
from pathlib import Path
import csv
from openpyxl import Workbook

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "sample-data"
OUT.mkdir(parents=True, exist_ok=True)
headers = ["Order Date", "SKU", "Units Sold", "Sales Amount", "Stock On Hand", "Lead Time Days"]
rows = []
for day in range(70):
    date = f"2025-01-{day + 1:02d}" if day < 31 else f"2025-02-{day - 30:02d}" if day < 59 else f"2025-03-{day - 58:02d}"
    for sku, quantity, stock in [("DEMO-001", 12 + day % 4, max(0, 120 - day * 2)), ("DEMO-002", 7 + (day % 3), max(0, 80 - day))]:
        rows.append([date, sku, quantity, quantity * 20, stock, 7])

with (OUT / "upload-demo.csv").open("w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(headers)
    writer.writerows(rows)

book = Workbook()
sheet = book.active
sheet.title = "Sales history"
sheet.append(headers)
for row in rows:
    sheet.append(row)
book.save(OUT / "upload-demo.xlsx")
print(f"Created {OUT / 'upload-demo.csv'} and {OUT / 'upload-demo.xlsx'}")
