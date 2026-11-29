"""Explicit, auditable normalization. No mean imputation or destructive outlier removal."""
import math
import re
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from .schema import FIELDS, NUMERIC, MEASURES, ProcessOptions
from .ingestion import DataError

NULLS = {'', 'null', 'none', 'nan', 'n/a', 'na'}

def number(value, style):
    value = str(value).strip()
    if value.lower() in NULLS:
        return None
    value = re.sub(r'[₹$€£¥%\s]', '', value)
    if value.startswith('(') and value.endswith(')'):
        value = '-' + value[1:-1]
    decimal, grouping = (',', '.') if style == 'decimal_comma' else ('.', ',')
    # Reject malformed grouping instead of silently changing the magnitude.
    integer = value.lstrip('+-').split(decimal)[0]
    if grouping in integer and not (re.fullmatch(r'\d{1,3}(?:' + re.escape(grouping) + r'\d{3})+', integer) or re.fullmatch(r'\d{1,2}(?:' + re.escape(grouping) + r'\d{2})*' + re.escape(grouping) + r'\d{3}', integer)):
        raise ValueError('Invalid thousands grouping for the selected number convention.')
    if decimal in value and grouping in value.split(decimal, 1)[1]:
        raise ValueError('Thousands separators cannot appear after the decimal separator.')
    value = value.replace(grouping, '').replace(decimal, '.')
    if not re.fullmatch(r'[-+]?(?:\d+(?:\.\d*)?|\.\d+)', value):
        raise ValueError('Not a valid number for the selected separator convention.')
    result = float(value)
    if not math.isfinite(result) or abs(result) > 1e15:
        raise ValueError('Number is not finite or exceeds the supported magnitude (10^15).')
    return result

def normalize_date(value, style):
    value = value.strip()
    if value.lower() in NULLS:
        return None
    if style == 'excel':
        parsed = datetime(1899, 12, 30) + timedelta(days=float(value))
    elif re.match(r'^\d{4}-\d{2}-\d{2}(?:$|[T ])', value):
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    else:
        if style == 'iso':
            raise ValueError('Expected YYYY-MM-DD or an ISO timestamp.')
        parts = re.fullmatch(r'(\d{1,2})[/-](\d{1,2})[/-](\d{4})', value)
        if parts and style == 'auto' and int(parts[1]) <= 12 and int(parts[2]) <= 12 and parts[1] != parts[2]:
            raise ValueError('Ambiguous date: select day-first or month-first.')
        day_first = style == 'day_first' or (style == 'auto' and parts is not None and int(parts[1]) > 12)
        if parts:
            a,b,y = map(int, parts.groups())
            parsed = datetime(y,b,a) if day_first else datetime(y,a,b)
        else:
            parsed = pd.to_datetime(value, dayfirst=day_first, errors='raise').to_pydatetime()
    if not 1900 <= parsed.year <= 2200:
        raise ValueError('Date must be between 1900 and 2200.')
    return parsed.date().isoformat()

def preprocess(parsed, options: ProcessOptions):
    mapping = options.mapping
    if not mapping or set(mapping) - FIELDS.keys():
        raise DataError('Choose valid normalized fields in the column mapping.')
    if len(set(mapping.values())) != len(mapping) or any(source not in parsed['columns'] for source in mapping.values()):
        raise DataError('Each mapped source column must exist and can be used only once.')
    if not MEASURES.intersection(mapping):
        raise DataError('Map at least one measure: sales quantity, revenue, or inventory. Other fields enable additional analytics.')
    normalized = []
    issues = []
    invalid_rows = set()
    seen = set()
    duplicates = set()
    missing = {field: 0 for field in mapping}
    trimmed = 0
    derived = 0
    custom = [column for column in parsed['columns'] if column not in mapping.values()]
    def issue(row, field, kind, message, severity='warning'):
        issues.append({'row': row, 'field': field, 'kind': kind, 'message': message, 'severity': severity})
        if severity == 'error':
            invalid_rows.add(row)
    for source, row_num in zip(parsed['rows'], parsed['source_rows']):
        signature = tuple(source[col] for col in parsed['columns'])
        if signature in seen:
            duplicates.add(row_num)
            issue(row_num, 'record', 'duplicate', 'Exact source-row duplicate. Kept unless you explicitly enable duplicate removal.')
        seen.add(signature)
        row = {'_source_row': row_num}
        for field, column in mapping.items():
            raw = source[column]
            value = raw.strip()
            trimmed += int(raw != value)
            try:
                if value == '' or (field in NUMERIC | {'date','promotion'} and value.lower() in NULLS):
                    value = None
                elif field in NUMERIC:
                    value = number(value, options.number_format)
                    if field in {'unit_price','unit_cost','lead_time'} and value < 0:
                        raise ValueError('Prices, costs, and lead time cannot be negative.')
                elif field == 'date':
                    value = normalize_date(value, options.date_format)
                elif field == 'promotion':
                    truth = {'1':True,'true':True,'yes':True,'y':True,'on':True,'0':False,'false':False,'no':False,'n':False,'off':False}
                    if value.lower() not in truth:
                        raise ValueError('Use true/false, yes/no, or 1/0 for promotions.')
                    value = truth[value.lower()]
            except (ValueError, TypeError, OverflowError) as exc:
                issue(row_num, field, 'invalid', str(exc), 'error' if field in MEASURES or field == 'date' else 'warning')
                value = None
            if value is None:
                missing[field] += 1
                if raw.strip().lower() in NULLS:
                    issue(row_num, field, 'missing', 'Missing value preserved; calculations requiring this value exclude the row.')
            row[field] = value
        if options.derive_revenue and row.get('revenue') is None and row.get('quantity') is not None and row.get('unit_price') is not None:
            row['revenue'] = row['quantity'] * row['unit_price']
            derived += 1
        if all(row.get(field) is None for field in MEASURES):
            issue(row_num, 'record', 'invalid', 'No usable quantity, revenue, or inventory measure.', 'error')
        if row.get('revenue') is not None and row.get('quantity') is not None and row.get('unit_price') is not None:
            expected = row['quantity'] * row['unit_price']
            if not math.isclose(expected, row['revenue'], abs_tol=.02, rel_tol=.001):
                issue(row_num, 'revenue', 'consistency', 'Reported revenue differs from quantity × price. This may reflect discounts, taxes, or returns; reported value retained.')
        for field in ('quantity','revenue','inventory'):
            if row.get(field) is not None and row[field] < 0:
                issue(row_num, field, 'signed_value', 'Negative measure retained; it may represent returns, credits, or backorders.')
        for column in custom:
            row[f'custom__{column}'] = source[column]
        normalized.append(row)
    # Statistical flags are descriptive, never automatically removed.
    outliers = set()
    for field in sorted(NUMERIC.intersection(mapping)):
        valid = [row[field] for row in normalized if row.get(field) is not None and row['_source_row'] not in invalid_rows]
        if len(valid) < 8:
            continue
        q1, q3 = np.percentile(valid, [25,75])
        iqr = q3-q1
        if iqr <= 0:
            continue
        for row in normalized:
            value = row.get(field)
            if value is not None and row['_source_row'] not in invalid_rows and (value < q1-1.5*iqr or value > q3+1.5*iqr):
                outliers.add(row['_source_row'])
                issue(row['_source_row'], field, 'outlier', 'Outside the 1.5×IQR range. Retained; review in business context.')
    accepted = [row for row in normalized if not (options.quarantine_invalid and row['_source_row'] in invalid_rows) and not (options.remove_duplicates and row['_source_row'] in duplicates)]
    quarantined = [row for row in normalized if row not in accepted] if len(normalized) < 100 else [row for row in normalized if (options.quarantine_invalid and row['_source_row'] in invalid_rows) or (options.remove_duplicates and row['_source_row'] in duplicates)]
    n = len(normalized)
    completeness = 1 - sum(missing.values()) / (n * len(mapping))
    score = round(100*(.5*(1-len(invalid_rows)/n)+.3*completeness+.2*(1-len(duplicates)/n)),1)
    dates = sorted(row['date'] for row in accepted if row.get('date'))
    identities = {row.get('product_id') or row.get('product_name') for row in accepted} - {None, ''}
    summary = {
        'total_records':n, 'valid_records':n-len(invalid_rows), 'invalid_records':len(invalid_rows),
        'processed_records':len(accepted), 'excluded_records':len(quarantined), 'duplicate_records':len(duplicates),
        'missing_values':sum(missing.values()), 'missing_by_field':missing, 'completeness':round(completeness*100,1),
        'outlier_records':len(outliers), 'quality_score':score, 'date_start':dates[0] if dates else None,
        'date_end':dates[-1] if dates else None, 'unique_products':len(identities), 'available_fields':sorted({field for row in accepted for field,value in row.items() if field in FIELDS and value is not None}),
        'actions':[f'Preserved original file; normalized {n} source records.',f'Trimmed {trimmed} mapped text values; normalized mapped dates/numbers with your selected conventions.',f'Derived {derived} missing revenue values from quantity × unit price.' if options.derive_revenue else 'Revenue derivation disabled.',f'Exact duplicate removal {"enabled" if options.remove_duplicates else "disabled"}; repeated transactions may be legitimate.',f'Invalid-row quarantine {"enabled" if options.quarantine_invalid else "disabled"}; excluded {len(quarantined)} records in total.',f'Preserved {len(custom)} custom columns with custom__ prefixes.',f'Ignored {parsed["blank_rows"]} entirely blank source rows; retained them in the original file.','Outliers and signed measures are flagged, never automatically removed.'],
        'score_method':'100 × (0.50 × valid-row ratio + 0.30 × mapped-field completeness before derivation + 0.20 × exact-source uniqueness). Descriptive quality, not model suitability.',
    }
    return {'records':accepted, 'excluded':quarantined, 'summary':summary, 'issues':issues, 'options':options.model_dump()}
