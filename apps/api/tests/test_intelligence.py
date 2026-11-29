import copy
from datetime import date,timedelta
import io
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.data.repository import Repository
from app.data.routes import get_repository
from app.data.demo import generate_demo
from app.data.ingestion import read_file,preview,DataError
from app.data.preprocessing import preprocess
from app.data.schema import ProcessOptions
from app.intelligence.engine import forecast,inventory,scenario,copilot,MODELS


def rows(n=70):
    return [{'_source_row':i+2,'date':(date(2025,1,1)+timedelta(days=i)).isoformat(),'product_id':'X','quantity':10.,'revenue':100.,'unit_cost':5.,'inventory':0.,'lead_time':2.} for i in range(n)]

def test_constant_forecast_and_chronological_evaluation():
    f=forecast(rows(),'X',14)
    assert f['total']==140
    assert len(f['forecast'])==14
    assert f['forecast'][0]['date']=='2025-03-12'
    assert f['test_metrics']['mae']==0
    assert f['test_metrics']['rmse']==0
    assert f['test_metrics']['r2'] is None
    assert f['test_metrics']['mape_percent']==0
    assert f['splits']['train']+f['splits']['validation']+f['splits']['test']==70
    assert f['splits']['train_end']<f['splits']['validation_end']<f['evaluation'][0]['date']
    assert f['model']==MODELS[0]
    assert len(f['comparison'])==4


def test_test_data_cannot_select_model():
    data=rows(100)
    for i,r in enumerate(data):r['quantity']=10+i%7
    original=forecast(data,'X')
    altered=copy.deepcopy(data)
    for r in altered[-original['splits']['test']:]:r['quantity']=1000
    new=forecast(altered,'X')
    assert new['model']==original['model']
    assert [r['validation_mae'] for r in new['comparison']]==[r['validation_mae'] for r in original['comparison']]
    assert new['test_metrics']['mae']>original['test_metrics']['mae']


def test_no_invention_for_gaps_returns_or_insufficient_history():
    with pytest.raises(DataError):forecast(rows(20),'X')
    with pytest.raises(DataError):forecast(rows()[:40]+rows()[41:],'X')
    data=rows();data[-2]['quantity']=-1
    with pytest.raises(DataError):forecast(data,'X')
    with pytest.raises(DataError):forecast(rows(),'Absent')


def test_zero_demand_wape_and_stock_cover_are_unavailable():
    data=rows()
    for r in data:r['quantity']=0
    assert forecast(data,'X')['test_metrics']['wape_percent'] is None
    assert inventory(data)['rows'][0]['days_cover'] is None
    assert inventory(data)['at_risk']==0


def test_inventory_formula_observed_lead_and_stale_guard():
    data=rows();r=inventory(data)['rows'][0]
    assert r['safety_stock']==0
    assert r['reorder_point']==20
    assert r['reorder_quantity']==160
    assert r['risk']=='Stockout'
    for row in data:row.pop('lead_time')
    fallback=inventory(data,lead=7)['rows'][0]
    assert fallback['reorder_quantity']==210
    assert fallback['lead_source']=='Assumed fallback'
    data[-1]['inventory']=None
    assert inventory(data)['rows'][0]['reorder_quantity'] is None


def test_scenario_is_explicit_proportional_arithmetic():
    data=rows(2)
    s=scenario(data,{'currency':'USD'},demand_pct=20,price_pct=10,cost_pct=5)
    assert s['baseline']['revenue']==200
    assert s['scenario']['revenue']==pytest.approx(264)
    assert s['scenario']['gross_profit']==pytest.approx(138)
    assert scenario(data,{'currency':'USD'},demand_pct=-100)['scenario']['quantity']==0
    with pytest.raises(DataError):scenario([{'quantity':2}],{'currency':'USD'})

@pytest.fixture
def client(tmp_path):
    app.dependency_overrides[get_repository]=lambda:Repository(tmp_path)
    with TestClient(app,headers={'X-Workspace-Key':'c'*32}) as c:yield c
    app.dependency_overrides.clear()


def test_integrated_demo_routes_and_reports(client):
    demo=client.post('/api/v1/data/demo').json()
    path='/api/v1/data/datasets/'+demo['dataset']['id']
    assert len(client.get(path+'/intelligence').json()['products'])==6
    f=client.get(path+'/forecast?product=P001&horizon=7')
    assert f.status_code==200 and len(f.json()['forecast'])==7
    assert client.get(path+'/forecast?product=P001&horizon=100').status_code==422
    inv=client.get(path+'/inventory').json()
    assert len(inv['rows'])==6
    assert client.get(path+'/inventory?service=1').status_code==422
    assert client.post(path+'/scenario',json={'demand_pct':10}).status_code==200
    assert client.post(path+'/scenario',json={'price_pct':-101}).status_code==422
    for question,intent in [('Summarize revenue and profit','summary'),('Which products sell the most?','products'),('What are the inventory risks?','inventory'),('Forecast the selected product','forecast'),('How good is my data?','quality'),('Write a poem','unsupported')]:
        response=client.post(path+'/copilot',json={'question':question,'product':'P001'})
        assert response.status_code==200,response.text
        assert response.json()['intent']==intent
        assert response.json()['provider']=='Deterministic analytics; no generative LLM'
    pdf=client.get(path+'/report?format=pdf&product=P001')
    assert pdf.status_code==200,pdf.text[:100] if pdf.status_code!=200 else ''
    assert pdf.content.startswith(b'%PDF') and len(pdf.content)>10000
    assert pdf.headers['content-type']=='application/pdf'
    csv=client.get(path+'/report?format=csv&product=P001')
    assert 'forecast' in csv.text and 'inventory' in csv.text and 'coverage' in csv.text
    assert client.get(path+'/forecast?product=P001',headers={'X-Workspace-Key':'d'*32}).status_code==404
    assert client.get(path+'/report',headers={'X-Workspace-Key':'d'*32}).status_code==404


def test_sparse_upload_is_still_reportable_without_forecast(client):
    value=client.post('/api/v1/data/upload',files={'file':('service.csv',b'product_name,revenue\nConsulting,100\n')}).json()
    path='/api/v1/data/datasets/'+value['dataset']['id']
    assert client.post(path+'/process',json={'mapping':value['mapping']}).status_code==200
    assert client.get(path+'/forecast?product=Consulting').status_code==422
    assert client.get(path+'/report?format=pdf').status_code==200
    assert client.get(path+'/inventory').json()['excluded'][0]['reason']
