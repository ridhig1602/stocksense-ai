"""Local, reproducible forecasting and decision support. No external AI provider."""
from datetime import date, timedelta
from statistics import NormalDist
import math
import re
import numpy as np
from app.data.ingestion import DataError
from app.data.analytics import analytics

from .models import MODELS, metrics, run

def identity(row):
    return row.get('product_id') or row.get('product_name')

def products(records):
    return sorted({str(identity(r)) for r in records if identity(r) is not None})

def history(records, product, aggregate=False):
    selected = records if aggregate else [r for r in records if identity(r) == product]
    if not selected:
        raise DataError('Select an identified product from this dataset.')
    daily = {}
    bad_days = set()
    for row in selected:
        day, qty = row.get('date'), row.get('quantity')
        if not day:
            continue
        if qty is None or qty < 0:
            bad_days.add(day)
            continue
        daily[day] = daily.get(day, 0) + qty
    for day in bad_days:
        daily.pop(day, None)
    if not daily:
        raise DataError('Forecasting needs dated non-negative quantities. Missing values and returns are not imputed.')
    end = date.fromisoformat(max(daily))
    days = []
    cursor = end
    while cursor.isoformat() in daily and len(days) < 1095:
        days.append(cursor.isoformat())
        cursor -= timedelta(days=1)
    days.reverse()
    if len(days) < 42:
        raise DataError(f'{product}: need at least 42 consecutive observed days with non-negative quantities; found {len(days)} at the end of usable history. Missing days are unknown, not zero.')
    return days, np.array([daily[d] for d in days], dtype=float), len(daily)-len(days)

def forecast(records, product, horizon=30, artifact_store=None, scope='product', allow_train=True):
    days, values, omitted = history(records, product, aggregate=scope=='aggregate')
    return run(days,values,omitted,'All business' if scope=='aggregate' else product,horizon,artifact_store,scope,allow_train)

def inventory(records, service=.95, lead=7, review=14, artifact_store=None, slow_days=90):
    rows=[]; excluded=[]
    classes=abc_classification(records)
    ids=products(records)
    for product in ids[:200]:
        selected=[r for r in records if identity(r)==product]
        stock_rows=[r for r in selected if r.get('inventory') is not None and r.get('date')]
        if not stock_rows:
            excluded.append({'product':product,'reason':'Needs a dated inventory snapshot.'});continue
        stock=max(stock_rows,key=lambda r:(r['date'],r['_source_row']))
        try:
            days, values, _ = history(records,product)
            demand=forecast(records,product,30,artifact_store,allow_train=False) if artifact_store else None
        except DataError as exc:
            excluded.append({'product':product,'reason':str(exc)});continue
        lead_rows=[r for r in selected if r.get('lead_time') is not None and r.get('date') and r['date']<=days[-1]]
        source=max(lead_rows,key=lambda r:(r['date'],r['_source_row'])) if lead_rows else None
        lead_days=float(source['lead_time']) if source else float(lead)
        if lead_days>365:
            excluded.append({'product':product,'reason':'Lead time exceeds the supported planning range (365 days).'});continue
        mean=demand['total']/30 if demand else float(np.mean(values[-28:]))
        sd=float(np.std(values[-28:],ddof=1))
        safety=NormalDist().inv_cdf(service)*sd*math.sqrt(lead_days)
        reorder=mean*lead_days+safety
        target=mean*(lead_days+review)+safety
        stock_qty=stock['inventory']
        stale=stock['date']!=days[-1]
        risk='Snapshot mismatch' if stale else 'Stockout' if stock_qty<=0 and mean>0 else 'Reorder' if stock_qty<=reorder and target>stock_qty else 'Excess' if stock_qty>target*2 else 'Healthy'
        rows.append({'product':product,'stock':stock_qty,'stock_date':stock['date'],'demand_as_of':days[-1], 'forecast_daily':round(mean,6), 'lead_days':lead_days,'lead_source':'Observed' if source else 'Assumed fallback', 'safety_stock':math.ceil(safety),'reorder_point':math.ceil(reorder),'target_stock':math.ceil(target),'reorder_quantity':None if stale else max(0,math.ceil(target-stock_qty)) if stock_qty<=reorder else 0,'days_cover':round(max(0,stock_qty)/mean,1) if mean>0 else None,'risk':risk,'abc_class':classes.get(product,{}).get('abc_class'),'abc_revenue':classes.get(product,{}).get('revenue'),'slow_moving':stock_qty>0 and (mean==0 or stock_qty/mean>slow_days),'demand_method':demand['model'] if demand else 'Observed trailing 28-day mean','recommendation':'Refresh the stock snapshot before purchasing.' if stale else 'Review replenishment to target stock.' if risk in ['Reorder','Stockout'] else 'Review excess holdings and pause discretionary purchases.' if risk=='Excess' else 'Monitor stock at the next review.'})
    return {'rows':rows,'excluded':excluded,'unexamined_products':max(0,len(ids)-200),'at_risk':sum(r['risk'] in ['Stockout','Reorder'] for r in rows),'reorder_units':sum(r['reorder_quantity'] or 0 for r in rows),'assumptions':{'service_level':service,'fallback_lead_days':lead,'review_days':review,'slow_days_threshold':slow_days},'classifications':list(classes.values())[:500],'methodology':'Demand uses a matching persisted 30-day forecast when available, otherwise the observed trailing 28-day mean; opening inventory never trains a full catalogue. Excess means stock exceeds twice target stock. ABC uses historical (not annualized) non-negative revenue totals only for products with complete revenue coverage; A covers the first 80% and B the next 15%, including the threshold-crossing item; C the remainder. Missing revenue yields no class. Slow-moving means positive stock with more than the configured days of forecast/observed demand coverage, including zero demand. Safety stock = normal service factor × observed last-28-day demand standard deviation × sqrt(lead days). Reorder point = mean daily demand × lead + safety stock. If at/below the point, buy to lead + review coverage plus safety stock. No on-order, reserved stock, MOQ or supplier variability is available; recommendations are indicative. Stock snapshots not aligned to the final demand date suppress purchasing quantities. Only the first 200 identified products are evaluated.'}

def abc_classification(records):
    groups={}
    for row in records:
        product=identity(row)
        if product is not None:groups.setdefault(product,[]).append(row)
    result={p:{'product':p,'abc_class':None,'revenue':sum(r['revenue'] for r in group) if all(r.get('revenue') is not None for r in group) else None} for p,group in groups.items()}
    valid=sorted([r for r in result.values() if r['revenue'] is not None and r['revenue']>=0],key=lambda r:(-r['revenue'],r['product']))
    total=sum(r['revenue'] for r in valid);cumulative=0
    if total>0:
        for row in valid:
            row['abc_class']='C' if row['revenue']==0 else 'A' if cumulative/total<.8 else 'B' if cumulative/total<.95 else 'C'
            cumulative+=row['revenue']
    return result

def supply_scenario(records,product,demand_pct=0,delay_days=0,replenishment_qty=0,lead=7,review=14,artifact_store=None):
    selected=[r for r in records if identity(r)==product]
    baseline=inventory(selected,lead=lead,review=review,artifact_store=artifact_store)
    if not baseline['rows']:raise DataError(baseline['excluded'][0]['reason'] if baseline['excluded'] else 'Select an identified product with demand history and dated stock.')
    row=baseline['rows'][0]
    if row['stock_date']!=row['demand_as_of']:raise DataError('Update the stock snapshot to the demand history date before simulating replenishment.')
    daily=row['forecast_daily']*(1+demand_pct/100);arrival=row['lead_days']+delay_days
    remaining=row['stock']-daily*arrival
    return {'product':product,'as_of':row['demand_as_of'],'baseline':row,'assumptions':{'demand_change_percent':demand_pct,'supplier_delay_days':delay_days,'replenishment_quantity':replenishment_qty,'fallback_lead_days':lead,'review_days':review},
        'estimate':{'daily_demand':round(daily,4),'arrival_days':arrival,'stock_at_arrival_before_receipt':round(remaining,4),'shortfall_before_receipt':round(max(0,-remaining),4),'net_stock_after_receipt':round(remaining+replenishment_qty,4),'days_cover_after_receipt':round(max(0,remaining+replenishment_qty)/daily,2) if daily>0 else None},
        'methodology':'Hypothetical estimate from the dataset as-of date. Constant scaled daily demand is consumed before an assumed delivery at observed/fallback lead time plus delay. Negative balance represents unmet demand/backlog; receipt offsets that balance. No automatic order, demand elasticity, or delivery guarantee.'}


def scenario(records, options, demand_pct=0, price_pct=0, cost_pct=0, product=None):
    selected=[r for r in records if not product or identity(r)==product]
    complete=[r for r in selected if all(r.get(k) is not None for k in ['quantity','revenue','unit_cost'])]
    if not complete:raise DataError('Scenario calculations need quantity, revenue and unit cost in the same records.')
    qty=sum(r['quantity'] for r in complete); revenue=sum(r['revenue'] for r in complete); cost=sum(r['quantity']*r['unit_cost'] for r in complete)
    d,p,c=1+demand_pct/100,1+price_pct/100,1+cost_pct/100
    return {'coverage':len(complete),'total_records':len(selected),'currency':options['currency'],'baseline':{'quantity':qty,'revenue':revenue,'cost':cost,'gross_profit':revenue-cost},'scenario':{'quantity':qty*d,'revenue':revenue*d*p,'cost':cost*d*c,'gross_profit':revenue*d*p-cost*d*c},'assumptions':{'demand_change_percent':demand_pct,'price_change_percent':price_pct,'cost_change_percent':cost_pct},'methodology':'Hypothetical proportional changes applied to complete historical rows, preserving reported revenue and mix. No causal price elasticity, seasonality response, operating costs, taxes, capacity, or forecast effect is inferred.'}

QUESTIONS=['Summarize revenue and profit','Which products sell the most?','What are the inventory risks?','Forecast the selected product','How good is my data?']
def copilot(records, options, summary, question, product=None, artifact_store=None):
    q=question.lower().strip()
    stats=analytics(records,options)
    if re.search(r'\b(forecast|predict|demand next)\b',q):
        if not product:return {'answer':'Choose a product in the selector to request its 30-day forecast.','intent':'forecast','rows':[]}
        f=forecast(records,product,30,artifact_store)
        return {'intent':'forecast','answer':f"{product}: {f['total']:,.2f} {options['unit']} forecast over 30 days after {f['as_of']}, using {f['model']}. Held-out MAE: {f['test_metrics']['mae']:.2f}. Forecasts are estimates, not guarantees.",'rows':f['forecast']}
    if re.search(r'\b(inventory|stock|reorder|risk)\b',q):
        result=inventory(records,artifact_store=artifact_store)
        return {'intent':'inventory','answer':f"{result['at_risk']} products need attention among {len(result['rows'])} evaluated. {len(result['excluded'])} were excluded for missing/insufficient data. Uses 95% service level, observed lead time or a 7-day fallback, and a 14-day review period. Stale snapshots do not produce purchase quantities.",'rows':result['rows']}
    if re.search(r'\b(quality|missing|duplicates|data)\b',q):
        return {'intent':'quality','answer':f"Quality score {summary['quality_score']}/100; {summary['processed_records']} processed records, {summary['missing_values']} missing mapped values, {summary['duplicate_records']} exact duplicate records. This is input quality, not model accuracy.",'rows':[]}
    if re.search(r'\b(product|products|bestseller|best|sell)\b',q):
        rows=sorted([r for r in stats['products'] if r['quantity'] is not None],key=lambda r:r['quantity'],reverse=True)[:10]
        return {'intent':'products','answer':'Highest recorded net quantities among the returned product groups. Returns may affect ranking. See analytics for full coverage and filters.','rows':rows}
    if re.search(r'\b(revenue|profit|sales|summary|summarize)\b',q):
        k=stats['kpis']; fmt=lambda v:'unavailable' if v is None else f'{v:,.2f}'
        return {'intent':'summary','answer':f"Recorded revenue: {fmt(k['revenue'])} {options['currency']}. Gross profit: {fmt(k['gross_profit'])} {options['currency']}, covering {stats['coverage']['profit_rows']} of {stats['row_count']} rows. Operating expenses are excluded.",'rows':[]}
    return {'intent':'unsupported','answer':'I support dataset summaries, product rankings, data quality, inventory risks, and a selected-product forecast. I use fixed intent rules and calculated data, not a generative LLM. Try a suggested question.','rows':[]}
