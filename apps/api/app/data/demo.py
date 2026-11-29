"""Seeded synthetic commerce data, intentionally independent of ingestion/analytics."""
import csv
import io
import math
import random
from datetime import date, timedelta

SEED = 20261129

def generate_demo() -> bytes:
    rng = random.Random(SEED)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['order_date','sku','product_name','category','units_sold','selling_price','unit_cost','revenue','current_inventory','supplier_lead_time','customer_id','region','promotion','channel'])
    categories = ['Everyday essentials','Lifestyle','Accessories']
    start = date(2025, 1, 1)
    for day in range(365):
        when = start + timedelta(days=day)
        season = 1 + .25 * math.sin(2 * math.pi * day / 365) + (.2 if when.weekday() >= 5 else 0)
        for product in range(6):
            promo = day % 29 < 3
            quantity = max(0, round((9 + product * 3) * season * (1.2 if promo else 1) + rng.gauss(0, 3)))
            price = 15 + product * 8
            writer.writerow([when.isoformat(),f'P{product+1:03}',f'Item {chr(65+product)}',categories[product//2],quantity,price,round(price*.57,2),quantity*price, max(0, 200+product*30-(day%14)*quantity),3+product,f'C{rng.randint(1,80):03}',rng.choice(['North','South','East','West']),int(promo),rng.choice(['Online','In person'])])
    return output.getvalue().encode()
