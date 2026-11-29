import io
import json
import hashlib
import pytest
from openpyxl import Workbook
from fastapi.testclient import TestClient
from app.main import app
from app.data.routes import get_repository
from app.data.repository import Repository
from app.data.ingestion import read_file, preview, DataError
from app.data.preprocessing import preprocess, number, normalize_date
from app.data.schema import ProcessOptions
from app.data.analytics import analytics
from app.data.demo import generate_demo

@pytest.fixture
def client(tmp_path):
    repository=Repository(tmp_path)
    app.dependency_overrides[get_repository]=lambda: repository
    with TestClient(app, headers={'X-Workspace-Key':'a'*32}) as client:
        yield client
    app.dependency_overrides.clear()

BASE='/api/v1/data'
def ingest(client, content, filename='business.csv'):
    response=client.post(BASE+'/upload', files={'file':(filename,content)})
    assert response.status_code==201, response.text
    return response.json()
def process(client, value, **options):
    response=client.post(f'{BASE}/datasets/{value["dataset"]["id"]}/process',json={'mapping':value['mapping'],**options})
    assert response.status_code==200, response.text
    return response.json()
def calculate(text, **options):
    parsed=read_file(text.encode(),'test.csv')
    return preprocess(parsed,ProcessOptions(mapping=preview(parsed)['mapping'],**options))

@pytest.mark.parametrize('content', [b'',b'quantity\n',b'quantity,quantity\n1,2',b'quantity,name\n1,a,b',b'quantity\n"unterminated',b'\x00\x01',b'quantity\n\xff'])
def test_malformed_files(client,content):
    assert client.post(BASE+'/upload',files={'file':('bad.csv',content)}).status_code==422
    assert client.get(BASE+'/datasets').json()==[]

def test_aliases_manual_mapping_original_and_exports(client):
    raw=b'When,Article,Units Sold,Price,Cost Per Unit,My business dimension\n2025-01-01,0001,2,10,6,=HYPERLINK("evil")\n2025-01-02,0001,3,10,,online\n'
    value=ingest(client,raw,'business-'+'x'*160+'.csv')
    assert value['dataset']['name'].endswith('.csv')
    assert value['mapping']['quantity']=='Units Sold'
    assert 'date' not in value['mapping']
    value['mapping']['date']='When'
    detail=process(client,value,currency='USD',unit='boxes')
    assert detail['summary']['processed_records']==2
    assert detail['preview'][0]['product_id']=='0001'
    assert detail['preview'][0]['revenue']==20
    identifier=value['dataset']['id']
    result=client.get(f'{BASE}/datasets/{identifier}/analytics').json()
    assert result['kpis']['revenue']==50
    assert result['kpis']['gross_profit']==8
    assert result['kpis']['gross_margin']==40
    assert result['coverage']['profit_rows']==1
    assert result['currency']=='USD'
    original=client.get(f'{BASE}/datasets/{identifier}/export?kind=original')
    assert original.content==raw
    assert value['dataset']['sha256']==hashlib.sha256(raw).hexdigest()
    exported=client.get(f'{BASE}/datasets/{identifier}/export').text
    assert "'=HYPERLINK" in exported and 'custom__My business dimension' in exported
    assert client.get(f'{BASE}/datasets/{identifier}/export?kind=summary').json()['options']['unit']=='boxes'
    assert client.get(f'{BASE}/datasets/{identifier}/records?search=online').json()['total']==1
    assert client.get(f'{BASE}/datasets/{identifier}/analytics?product=absent').json()['kpis']['revenue'] is None
    assert client.get(f'{BASE}/datasets/{identifier}/analytics?start=2026-01-01&end=2025-01-01').status_code==422

@pytest.mark.parametrize('text', ['sku,stock\nX,12\nY,0\n','date,qty\n2025-01-01,4\n2025-01-02,6\n','department,sales\nConsulting,120\nSubscriptions,230\n','product_name,quantity\nMeal,3\nService,2\n'])
def test_optional_schema_analytics(client,text):
    value=ingest(client,text.encode())
    detail=process(client,value)
    response=client.get(f'{BASE}/datasets/{value["dataset"]["id"]}/analytics')
    assert response.status_code==200,response.text
    result=response.json()
    assert result['kpis']['gross_profit'] is None
    assert not next(c for c in detail['capabilities'] if c['id']=='profitability')['enabled']
    if 'stock' in text:
        assert result['kpis']['inventory_quantity']==12
        assert result['series']==[]
    json.dumps(result,allow_nan=False)

def test_dates_duplicates_quarantine_and_no_silent_imputation():
    text='date,sku,quantity,unit_price\n02/03/2025,A,2,10\n02/03/2025,A,2,10\n31/02/2025,B,3,20\n2025-03-02,C,,30\n2025-03-02,D,-2,10\n'
    auto=calculate(text)
    assert auto['summary']['invalid_records']==4
    explicit=calculate(text,date_format='day_first')
    assert explicit['summary']['processed_records']==3
    assert explicit['summary']['duplicate_records']==1
    assert explicit['records'][0]['date']=='2025-03-02'
    assert explicit['records'][-1]['revenue']==-20
    removed=calculate(text,date_format='day_first',remove_duplicates=True)
    assert len(removed['records'])==2
    retained=calculate(text,date_format='day_first',quarantine_invalid=False,derive_revenue=False)
    assert len(retained['records'])==5
    assert retained['records'][3]['quantity'] is None
    assert 'revenue' not in retained['records'][0]

@pytest.mark.parametrize('value,style,expected',[('1,234.56','decimal_dot',1234.56),('1.234,56','decimal_comma',1234.56),('1,23,456.50','decimal_dot',123456.5),('(£20.5)','decimal_dot',-20.5),('12%','decimal_dot',12)])
def test_number_conventions(value,style,expected):
    assert number(value,style)==expected

@pytest.mark.parametrize('value', ['1,2,3','12,34','Infinity','NaNish','1.2,345','1e5','999999999999999999'])
def test_bad_numbers_not_reinterpreted(value):
    with pytest.raises(ValueError):number(value,'decimal_dot')

def test_outliers_consistency_optional_errors_and_identifiers():
    result=calculate('sku,quantity,revenue,unit_price,unit_cost\n'+'\n'.join(f'NA,{q},{q*12},10,wrong' for q in [1,2,3,4,5,6,7,8,100]))
    assert result['summary']['outlier_records']==1
    assert len(result['records'])==9
    assert result['records'][0]['product_id']=='NA'
    assert result['summary']['invalid_records']==0
    assert any(i['kind']=='consistency' for i in result['issues'])
    assert all(r['unit_cost'] is None for r in result['records'])

def test_inventory_uses_latest_snapshot_and_filters():
    result=calculate('date,sku,quantity,stock,unit_cost,category\n2025-01-01,A,2,100,5,First\n2025-01-02,A,4,90,5,First\n2025-01-02,A,1,80,5,First\n2025-01-01,B,3,20,10,Second\n')
    stats=analytics(result['records'],result['options'])
    assert stats['kpis']['inventory_quantity']==100
    assert stats['kpis']['inventory_value']==600
    assert stats['inventory_series'][0]['inventory']==100
    assert analytics(result['records'],result['options'],category='First')['kpis']['quantity']==7
    assert analytics(result['records'],result['options'],end='2025-01-01')['kpis']['inventory_quantity']==120

def test_demo_reproducibility_and_actual_statistics(client):
    assert generate_demo()==generate_demo()
    response=client.post(BASE+'/demo')
    assert response.status_code==201,response.text
    value=response.json()
    assert value['dataset']['synthetic'] is True
    assert value['summary']['processed_records']==2190
    stats=client.get(f'{BASE}/datasets/{value["dataset"]["id"]}/analytics').json()
    assert len(stats['series'])==12
    assert stats['kpis']['products']==6
    assert stats['coverage']['profit_rows']==2190
    assert len(stats['seasonality'])==84
    assert len(stats['promotions'])==2
    assert stats['growth']['value'] is not None
    assert stats['kpis']['revenue']==pytest.approx(sum(x['revenue'] for x in stats['series']))

def workbook(formula=False):
    book=Workbook();sheet=book.active;sheet.title='Stock';sheet.append(['sku','stock']);sheet.append(['001','=1+2' if formula else 3])
    sales=book.create_sheet('Sales');sales.append(['date','qty']);sales.append(['2025-01-01',4])
    output=io.BytesIO();book.save(output);return output.getvalue()

def test_xlsx_sheets_and_formula_rejection(client):
    value=ingest(client,workbook(),'business.xlsx');identifier=value['dataset']['id']
    assert value['sheets']==['Stock','Sales']
    other=client.get(f'{BASE}/datasets/{identifier}/preview?sheet=Sales').json()
    assert other['mapping']=={'date':'date','quantity':'qty'}
    process(client,{**value,'mapping':other['mapping']},sheet='Sales')
    assert client.post(BASE+'/upload',files={'file':('formula.xlsx',workbook(True))}).status_code==422
    assert client.post(BASE+'/upload',files={'file':('broken.xlsx',b'not a workbook')}).status_code==422
    assert client.get(f'{BASE}/datasets/{identifier}/preview?sheet=Absent').status_code==422

def test_mapping_errors_and_validate_does_not_save(client):
    value=ingest(client,b'date,qty\nnot-a-date,wrong\n');path=f'{BASE}/datasets/{value["dataset"]["id"]}'
    for mapping in [{'date':'date'},{'quantity':'missing'},{'quantity':'qty','revenue':'qty'},{'made_up':'qty'}]:
        assert client.post(path+'/process',json={'mapping':mapping}).status_code==422
    review=client.post(path+'/validate',json={'mapping':value['mapping']})
    assert review.status_code==200
    assert review.json()['summary']['processed_records']==0
    assert client.get(path).json()['dataset']['status']=='uploaded'
    assert client.get(path+'/analytics').status_code==409
    assert client.post(path+'/process',json={'mapping':value['mapping']}).status_code==422

def test_local_workspace_isolation_and_deletion(client):
    value=ingest(client,b'qty\n3\n');path=f'{BASE}/datasets/{value["dataset"]["id"]}'
    process(client,value)
    other={'X-Workspace-Key':'b'*32}
    for suffix in ['', '/preview','/records','/analytics','/export?kind=original']:
        assert client.get(path+suffix,headers=other).status_code==404
    assert client.delete(path,headers=other).status_code==404
    assert client.get(BASE+'/datasets',headers=other).json()==[]
    assert client.get(BASE+'/datasets',headers={'X-Workspace-Key':'bad'}).status_code==422
    assert client.delete(path).status_code==204
    assert client.get(path).status_code==404
    assert client.get(BASE+'/datasets').json()==[]

def test_limits_and_supported_formats(client):
    assert client.post(BASE+'/upload',files={'file':('x.xls',b'a\n1')}).status_code==422
    assert client.post(BASE+'/upload',files={'file':('big.csv',b'x'*(10*1024*1024+1))}).status_code==422
    with pytest.raises(DataError):read_file(('qty\n'+'1\n'*50001).encode(),'many.csv')
    with pytest.raises(DataError):read_file((','.join(f'c{i}' for i in range(101))+'\n'+','.join('1' for _ in range(101))).encode(),'wide.csv')

def test_csv_delimiters_unicode_and_blank_rows():
    parsed=read_file('sku;qty;region\n001;2;東京\n;;\n002;3;Paris\n'.encode('utf-16'),'unicode.csv')
    assert parsed['blank_rows']==1 and parsed['source_rows']==[2,4]
    assert parsed['rows'][0]['region']=='東京'

def test_calendar_growth_gaps_are_not_zero_filled():
    result=calculate('date,quantity\n2025-01-01,10\n2025-01-31,10\n2025-03-01,20\n2025-03-31,20\n')
    stats=analytics(result['records'],result['options'])
    assert len(stats['series'])==2
    assert stats['growth']['value'] is None
    assert stats['variability']['observed_days']==4

def test_local_persistence_survives_repository_recreation(tmp_path):
    repo=Repository(tmp_path)
    raw=b'sku,quantity\nA,2\n'
    meta=repo.create('owner','saved.csv',raw)
    result=calculate(raw.decode())
    repo.save('owner',meta['id'],result)
    reopened=Repository(tmp_path)
    saved,processed=reopened.get('owner',meta['id'])
    assert saved['status']=='processed'
    assert processed['records'][0]['quantity']==2
    assert reopened.original(saved)==raw


def test_production_data_routes_remain_disabled(client,monkeypatch):
    from app.main import settings
    monkeypatch.setattr(settings,'environment','production')
    assert client.get(BASE+'/datasets').status_code==503
    assert client.post(BASE+'/demo').status_code==503
    assert client.get('/api/v1/health').status_code==200


def test_inventory_without_product_identity_is_not_a_stock_total(client):
    value=ingest(client,b'inventory\n5\n7\n')
    detail=process(client,value)
    assert not next(c for c in detail['capabilities'] if c['id']=='inventory')['enabled']
    stats=client.get(f'{BASE}/datasets/{value["dataset"]["id"]}/analytics').json()
    assert stats['kpis']['inventory_quantity'] is None
