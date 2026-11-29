"""Deterministic available-case analytics. Unknown values are never filled with zero."""
import math
import numpy as np
import pandas as pd
from .ingestion import DataError


def finite(value):
    return None if value is None or not math.isfinite(float(value)) else round(float(value), 4)


def capabilities(records):
    checks = {
        'demand': ('Demand trends', ['date','quantity']),
        'revenue': ('Revenue analytics', ['revenue']),
        'profitability': ('Gross profitability', ['revenue','quantity','unit_cost']),
        'inventory': ('Inventory snapshots', ['inventory']),
        'customers': ('Customer analysis', ['customer_id']),
        'promotions': ('Promotion comparison', ['promotion','quantity']),
        'categories': ('Category performance', ['category']),
    }
    result = [{'id':key,'label':label,'enabled':any(all(row.get(field) is not None for field in fields) for row in records), 'requires':fields} for key,(label,fields) in checks.items()]
    stock = next(item for item in result if item['id'] == 'inventory')
    stock['enabled'] = any(row.get('inventory') is not None and (row.get('product_id') or row.get('product_name')) for row in records)
    stock['requires'] = ['inventory', 'product_id or product_name']
    return result


def analytics(records, options, start=None, end=None, product=None, category=None, grain='monthly'):
    if start and end and start > end:
        raise DataError('The start date must not be after the end date.')
    source = pd.DataFrame(records)
    for col in ['date','product_id','product_name','category','quantity','unit_price','revenue','unit_cost','inventory','customer_id','promotion']:
        if col not in source:
            source[col] = None
    source['_product'] = source['product_id'].fillna(source['product_name']).fillna('Unspecified')
    products = sorted(str(x) for x in source['_product'].unique())
    categories = sorted(str(x) for x in source['category'].dropna().unique())
    df = source.copy()
    if start:
        df = df[df['date'].notna() & (df['date'] >= start)]
    if end:
        df = df[df['date'].notna() & (df['date'] <= end)]
    if product:
        df = df[df['_product'] == product]
    if category:
        df = df[df['category'] == category]
    def total(frame, column):
        return finite(pd.to_numeric(frame[column], errors='coerce').sum(min_count=1))
    def grouped(column):
        result = []
        for key, group in df.groupby(column, dropna=True, sort=False):
            result.append({'name':str(key), 'quantity':total(group,'quantity'), 'revenue':total(group,'revenue'), 'rows':len(group), 'product_name':next((str(v) for v in group['product_name'] if pd.notna(v)), None)})
        metric = 'revenue' if df['revenue'].notna().any() else 'quantity' if df['quantity'].notna().any() else 'rows'
        return sorted(result, key=lambda row: (row[metric] is not None, row[metric] if row[metric] is not None else 0), reverse=True)
    performance = grouped('_product')
    category_performance = grouped('category')
    revenue = total(df,'revenue')
    quantity = total(df,'quantity')
    complete_profit = df[['revenue','quantity','unit_cost']].notna().all(axis=1)
    profit_frame = df[complete_profit]
    gross_profit = finite((profit_frame['revenue'] - profit_frame['quantity'] * profit_frame['unit_cost']).sum(min_count=1))
    covered_revenue = total(profit_frame,'revenue')
    profit_by_product = []
    for key, group in profit_frame.groupby('_product'):
        profit_by_product.append({'name':str(key),'gross_profit':finite((group['revenue']-group['quantity']*group['unit_cost']).sum()),'rows':len(group)})
    dated = df[df['date'].notna()].copy()
    dated['_dt'] = pd.to_datetime(dated['date'])
    series = []
    seasonality = []
    variability = None
    growth = {'value':None, 'metric':'revenue' if revenue is not None else 'quantity', 'comparison':'Requires two complete calendar periods with a positive previous total.'}
    if len(dated):
        frequency = {'daily':'D','weekly':'W-SUN','monthly':'M'}[grain]
        dated['_period'] = dated['_dt'].dt.to_period(frequency)
        groups = list(dated.groupby('_period', sort=True))
        if len(groups) > 1500:
            raise DataError('More than 1,500 time buckets. Select a shorter date range or weekly/monthly aggregation.')
        for period, group in groups:
            series.append({'date':period.start_time.date().isoformat(), 'quantity':total(group,'quantity'), 'revenue':total(group,'revenue'), 'rows':len(group)})
        complete = [(period,group) for period,group in groups if period.start_time.date() >= dated['_dt'].min().date() and period.end_time.date() <= dated['_dt'].max().date()]
        if len(complete)>=2:
            (previous,old),(current,new)=complete[-2:]
            before,after=total(old,growth['metric']),total(new,growth['metric'])
            # Missing periods are not treated as zero and nonadjacent periods are not compared.
            if current.ordinal == previous.ordinal+1 and before is not None and before>0 and after is not None:
                growth={'value':finite((after-before)/before*100),'metric':growth['metric'],'comparison':f'{current} vs {previous}; complete observed calendar periods, not causal growth.'}
        daily = dated.groupby('_dt')['quantity'].sum(min_count=1).dropna()
        if len(daily):
            avg = finite(daily.mean())
            sd = finite(daily.std(ddof=1)) if len(daily)>1 else None
            variability={'mean_daily_quantity':avg,'std_daily_quantity':sd,'coefficient_of_variation':finite(sd/avg) if sd is not None and avg is not None and avg>0 else None,'observed_days':len(daily)}
            frame = daily.rename('quantity').reset_index()
            frame['month']=frame['_dt'].dt.month
            frame['weekday']=frame['_dt'].dt.day_of_week
            for (month,weekday), group in frame.groupby(['month','weekday']):
                seasonality.append({'month':int(month),'weekday':int(weekday),'mean_quantity':finite(group['quantity'].mean()),'observed_days':len(group)})
    promotion = []
    for key, group in df[df['promotion'].notna() & df['quantity'].notna()].groupby('promotion'):
        promotion.append({'name':'Promoted' if key else 'Not promoted','mean_quantity_per_row':finite(group['quantity'].mean()),'rows':len(group),'revenue':total(group,'revenue')})
    numeric = [col for col in ['quantity','revenue','unit_price','unit_cost','inventory'] if df[col].notna().sum()>=3 and df[col].nunique()>1]
    correlations = []
    for index, a in enumerate(numeric):
        for b in numeric[index+1:]:
            pairs = df[[a,b]].dropna().astype(float)
            if len(pairs)>=3 and pairs[a].nunique()>1 and pairs[b].nunique()>1:
                correlations.append({'a':a,'b':b,'value':finite(pairs[a].corr(pairs[b])),'pairs':len(pairs)})
    customers = []
    for key, group in df.groupby('customer_id', dropna=True):
        last_date = group['date'].dropna().max() if group['date'].notna().any() else None
        customers.append({'name':str(key),'rows':len(group),'revenue':total(group,'revenue'),'quantity':total(group,'quantity'),'last_date':last_date})
    customers.sort(key=lambda row:row['revenue'] if row['revenue'] is not None else row['rows'],reverse=True)
    # Inventory is a snapshot, not a transaction measure: select latest observation per product.
    stock = df[df['inventory'].notna() & (df['_product']!='Unspecified')].copy()
    snapshots = []
    inventory_series = []
    if len(stock):
        stock = stock.sort_values(['date','_source_row'], na_position='first')
        for _, row in stock.groupby('_product',sort=False).tail(1).iterrows():
            snapshots.append({'name':str(row['_product']),'inventory':finite(row['inventory']), 'as_of':row['date'] if pd.notna(row['date']) else None, 'value':finite(row['inventory']*row['unit_cost']) if pd.notna(row['unit_cost']) else None})
        historical = stock[stock['date'].notna()].copy()
        if len(historical):
            historical['_period'] = pd.to_datetime(historical['date']).dt.to_period({'daily':'D','weekly':'W-SUN','monthly':'M'}[grain])
            for period, group in historical.groupby('_period'):
                latest = group.groupby('_product').tail(1)
                inventory_series.append({'date':period.start_time.date().isoformat(),'inventory':total(latest,'inventory'),'products':len(latest)})
    insights = [f'{len(df):,} processed records match the current filters.']
    if performance:
        best=performance[0]
        insights.append(f'{best["name"]} ranks first by {"revenue" if revenue is not None else "quantity" if quantity is not None else "record count"} in the selected data.')
    if len(df) and len(profit_frame)<len(df):
        insights.append(f'Profitability covers {len(profit_frame):,} of {len(df):,} records; rows without revenue, quantity, and unit cost are excluded.')
    if len(dated)<len(df):
        insights.append(f'{len(df)-len(dated):,} records lack a usable date and are excluded from time-based analyses.')
    if len(promotion)==2:
        insights.append('Promotion comparisons are observational per-row averages. Product mix, timing, and other factors may explain differences.')
    insights.append('Unobserved dates are unknown, not zero-sales days. No forecasts or causal effects are calculated.')
    return {
        'row_count':len(df),'currency':options['currency'],'unit':options['unit'],
        'filters':{'products':products[:1000],'categories':categories[:1000],'product_count':len(products),'category_count':len(categories)},
        'kpis':{'revenue':revenue,'quantity':quantity,'products':int(df.loc[df['_product']!='Unspecified','_product'].nunique()),'customers':len(customers),'gross_profit':gross_profit,'gross_margin':finite(gross_profit/covered_revenue*100) if gross_profit is not None and covered_revenue is not None and covered_revenue>0 else None,'inventory_quantity':finite(sum(row['inventory'] for row in snapshots)) if snapshots else None,'inventory_value':finite(sum(row['value'] for row in snapshots if row['value'] is not None)) if any(row['value'] is not None for row in snapshots) else None},
        'coverage':{'revenue_rows':int(df['revenue'].notna().sum()),'quantity_rows':int(df['quantity'].notna().sum()),'profit_rows':len(profit_frame),'dated_rows':len(dated),'inventory_products':len(snapshots),'valued_inventory_products':sum(row['value'] is not None for row in snapshots)},
        'growth':growth,'series':series,'products':performance[:500],'categories':category_performance[:500],
        'slow_movers':sorted([row for row in performance if row['quantity'] is not None],key=lambda row:row['quantity'])[:10],
        'seasonality':seasonality,'variability':variability,'promotions':promotion,'correlations':correlations,
        'profitability':profit_by_product[:500], 'customers':customers[:500], 'inventory':snapshots[:500], 'inventory_series':inventory_series,
        'inventory_note':'Latest available snapshot per product within filters, not the sum of transaction-level stock. Date ties use the last source row. Undated values use source order. Historical totals include only products observed in each period; quantities may mix business units.',
        'insights':insights,'capabilities':capabilities(records),
        'limits':'Tables show at most 500 groups; selectors show 1,000 values. Aggregates use all matching records. For larger catalogues, use exact identifier filters through the API.',
    }
