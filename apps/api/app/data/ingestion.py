"""Bounded parsing; preserve strings/identifiers until the explicit mapping step."""
import csv
import io
import re
import zipfile
from datetime import date, datetime
from pathlib import Path
from openpyxl import load_workbook
from .schema import FIELDS

MAX_BYTES = 10 * 1024 * 1024
MAX_ROWS = 50_000
MAX_COLUMNS = 100
MAX_CELLS = 1_000_000
csv.field_size_limit(1_000_000)

class DataError(ValueError):
    pass

def normalized_header(value):
    return re.sub(r'[^a-z0-9]+', '_', str(value).lower()).strip('_')

def suggest_mapping(columns):
    mapping = {}
    for column in columns:
        key = normalized_header(column)
        for field, (_, aliases) in FIELDS.items():
            if key in aliases and field not in mapping:
                mapping[field] = column
                break
    return mapping

def read_file(content: bytes, filename: str, sheet: str | None = None):
    if not content or len(content) > MAX_BYTES:
        raise DataError('Choose a non-empty file no larger than 10 MiB.')
    suffix = Path(filename).suffix.lower()
    sheets = []
    book = None
    if suffix == '.csv':
        try:
            encoding = 'utf-16' if content.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
            text = content.decode(encoding)
        except UnicodeError as exc:
            raise DataError('CSV encoding is not supported. Save as UTF-8 or UTF-16 with a byte-order mark.') from exc
        if '\x00' in text:
            raise DataError('The file contains binary data, not a valid CSV.')
        try:
            dialect = csv.Sniffer().sniff(text[:16000], delimiters=',;\t|')
        except csv.Error:
            dialect = csv.excel
        iterator = csv.reader(io.StringIO(text), dialect=dialect, strict=True)
    elif suffix == '.xlsx':
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                entries = archive.infolist()
                if len(entries) > 2000 or sum(x.file_size for x in entries) > 50 * 1024 * 1024:
                    raise DataError('Workbook expands beyond the safe 50 MiB limit. Export a smaller sheet as CSV.')
                if any('vbaproject' in x.filename.lower() for x in entries):
                    raise DataError('Macro-containing workbooks are not supported.')
            book = load_workbook(io.BytesIO(content), read_only=True, data_only=False, keep_links=False)
            sheets = book.sheetnames
            selected = sheet or sheets[0]
            if selected not in sheets:
                raise DataError('That sheet does not exist in this workbook.')
            ws = book[selected]
            if (ws.max_column or 0) > MAX_COLUMNS or (ws.max_row or 0) > MAX_ROWS + 1:
                raise DataError('Workbook exceeds 50,000 rows or 100 columns. Remove unused formatted cells or export CSV.')
            def values():
                for cells in ws.iter_rows():
                    if any(cell.data_type == 'f' for cell in cells):
                        raise DataError('Formula cells are not evaluated. Export values-only XLSX or CSV first.')
                    yield [cell.value for cell in cells]
            iterator = values()
            sheet = selected
        except DataError:
            if book:
                book.close()
            raise
        except Exception as exc:
            raise DataError('Unable to read this XLSX. It may be corrupt, encrypted, or not an XLSX file.') from exc
    else:
        raise DataError('Only CSV and XLSX files are supported.')
    try:
        header = next(iterator, None)
        if not header or not any(value is not None and str(value).strip() for value in header):
            raise DataError('The first row must contain column names.')
        columns = [str(value).strip() if value is not None and str(value).strip() else f'Unnamed column {i+1}' for i, value in enumerate(header)]
        if len(columns) > MAX_COLUMNS or any(len(col) > 200 for col in columns):
            raise DataError('Use at most 100 columns with names of up to 200 characters.')
        if len(set(columns)) != len(columns):
            raise DataError('Duplicate column names found. Give each column a distinct name.')
        rows = []
        blanks = 0
        source_rows = []
        for source_row, values in enumerate(iterator, 2):
            if not any(value is not None and str(value).strip() for value in values):
                blanks += 1
                continue
            if len(values) != len(columns):
                raise DataError(f'Row {source_row} has {len(values)} cells; expected {len(columns)}. Check delimiters and quoting.')
            row = {}
            for column, value in zip(columns, values):
                if isinstance(value, (date, datetime)):
                    value = value.isoformat()
                value = '' if value is None else str(value)
                if len(value) > 10000:
                    raise DataError(f'Row {source_row} has a cell longer than 10,000 characters.')
                row[column] = value
            rows.append(row)
            source_rows.append(source_row)
            if len(rows) > MAX_ROWS or len(rows) * len(columns) > MAX_CELLS:
                raise DataError('This local release supports up to 50,000 rows and 1,000,000 cells per dataset.')
        if not rows:
            raise DataError('The file has no data records after its header.')
        return {'columns': columns, 'rows': rows, 'source_rows': source_rows, 'sheets': sheets, 'sheet': sheet, 'blank_rows': blanks}
    except DataError:
        raise
    except Exception as exc:
        raise DataError('Malformed file. Check its rows, quoting, and workbook structure.') from exc
    finally:
        if book:
            book.close()

def preview(parsed):
    types = {}
    for column in parsed['columns']:
        values = [row[column].strip() for row in parsed['rows'][:100] if row[column].strip()]
        numeric = sum(bool(re.fullmatch(r'[-+]?\d+(?:[.,]\d+)?', value)) for value in values)
        dated = sum(bool(re.match(r'^\d{4}-\d{2}-\d{2}|^\d{1,2}/\d{1,2}/\d{4}', value)) for value in values)
        types[column] = 'empty' if not values else 'date-like' if dated / len(values) > .8 else 'number-like' if numeric / len(values) > .8 else 'text'
    return {'columns': parsed['columns'], 'rows': parsed['rows'][:20], 'row_count': len(parsed['rows']), 'types': types, 'mapping': suggest_mapping(parsed['columns']), 'sheets': parsed['sheets'], 'sheet': parsed['sheet'], 'blank_rows': parsed['blank_rows']}
