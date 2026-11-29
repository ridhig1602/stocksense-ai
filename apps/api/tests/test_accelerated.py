import json
import numpy as np
import pytest
from app.data.repository import Repository
from app.data.ingestion import read_file,preview
from app.data.preprocessing import preprocess
from app.data.schema import ProcessOptions
from app.intelligence.models import ModelStore,feature_row,metrics,train_cached,recursive_predict,MODELS
from app.intelligence.engine import forecast,inventory,abc_classification,supply_scenario
from test_intelligence import rows,client


def saved(tmp_path):
    repo=Repository(tmp_path);data=rows(90)
    meta=repo.create('owner','history.csv',b'quantity\n10\n')
    return repo,meta,data,ModelStore(repo,'owner',meta['id'],meta)


def test_persisted_models_reuse_horizons_restart_and_real_estimators(tmp_path,monkeypatch):
    repo,meta,data,store=saved(tmp_path)
    first=forecast(data,'X',7,store)
    assert first['persisted'] and not first['cache_hit']
    artifacts=store.load_trusted_artifacts(json.dumps(['product','X']))
    assert set(artifacts['models'])==set(MODELS)
    for name in MODELS:
        values=recursive_predict(name,artifacts['models'][name],artifacts['days'],artifacts['values'],7)
        assert len(values)==7 and np.isfinite(values).all()
    reopened=ModelStore(Repository(tmp_path),'owner',meta['id'],meta)
    def forbidden(*args,**kwargs):raise AssertionError('Retraining cached models')
    monkeypatch.setattr('app.intelligence.models.train_cached',forbidden)
    for horizon in [7,30,60,90]:
        result=forecast(data,'X',horizon,reopened)
        assert result['cache_hit'] and result['run_id']==first['run_id']
        assert len(result['forecast'])==horizon


def test_model_invalidation_and_deletion(tmp_path):
    repo,meta,data,store=saved(tmp_path)
    forecast(data,'X',7,store)
    parsed=read_file(b'quantity\n10\n','x.csv')
    repo.save('owner',meta['id'],preprocess(parsed,ProcessOptions(mapping=preview(parsed)['mapping'])))
    with repo.connect() as db:assert db.execute('SELECT COUNT(*) FROM model_runs').fetchone()[0]==0
    changed=rows(90)
    for r in changed:r['quantity']=20
    new=forecast(changed,'X',7,store)
    assert new['total']==140 and not new['cache_hit']
    repo.delete('owner',meta['id'])
    with repo.connect() as db:assert db.execute('SELECT COUNT(*) FROM model_runs').fetchone()[0]==0


def test_features_and_metric_edge_cases():
    past=list(range(14))
    vector=feature_row(past,'2025-01-15',14)
    assert vector[:3]==[13,7,0]
    assert vector[3]==np.mean(past[-7:])
    assert vector[4]==np.mean(past)
    score=metrics([0,10,20],[1,8,22])
    assert score['mape_percent']==15 and score['mape_rows']==2
    assert score['r2']==.955
    assert metrics([0,0],[0,0])['mape_percent'] is None
    assert metrics([2,2],[1,3])['r2'] is None


def test_aggregate_and_missing_dates():
    data=rows(90)
    other=[{**r,'product_id':'Y','quantity':20} for r in data]
    assert forecast(data+other,None,30,scope='aggregate')['total']==900
    anonymous=[{k:v for k,v in r.items() if k!='product_id'} for r in data]
    assert forecast(anonymous,None,7,scope='aggregate')['total']==70
    with pytest.raises(ValueError):forecast(rows(42),'X',90)


def test_abc_slow_inventory_and_supply_arithmetic():
    records=[{'product_id':p,'revenue':v} for p,v in [('A',80),('B',15),('C',5),('D',None)]]
    classes=abc_classification(records)
    assert [classes[p]['abc_class'] for p in ['A','B','C','D']]==['A','B','C',None]
    data=rows(70)
    for r in data:r['inventory']=1000
    inv=inventory(data)
    assert inv['rows'][0]['slow_moving'] and inv['rows'][0]['risk']=='Excess'
    assert inv['rows'][0]['demand_method']=='Observed trailing 28-day mean'
    s=supply_scenario(data,'X',demand_pct=20,delay_days=3,replenishment_qty=100)
    assert s['estimate']['arrival_days']==5
    assert s['estimate']['stock_at_arrival_before_receipt']==940
    assert s['estimate']['net_stock_after_receipt']==1040
    for r in data:r.pop('unit_cost');r.pop('revenue')
    assert supply_scenario(data,'X')['estimate']['daily_demand']==10


def test_api_aggregate_model_evidence_and_supply(client):
    value=client.post('/api/v1/data/demo').json();path='/api/v1/data/datasets/'+value['dataset']['id']
    f=client.get(path+'/forecast?scope=aggregate&horizon=90')
    assert f.status_code==200,f.text
    assert f.json()['scope']=='aggregate' and len(f.json()['comparison'])==4
    again=client.get(path+'/model-evidence?scope=aggregate&horizon=7').json()
    assert again['cache_hit'] and again['provenance']['synthetic']
    assert set(again['model_predictions'])==set(MODELS)
    assert client.get(path+'/forecast').status_code==422
    result=client.post(path+'/supply-scenario',json={'product':'P001','delay_days':3,'replenishment_qty':50})
    assert result.status_code==200 and result.json()['estimate']['arrival_days']>=3
    assert client.post(path+'/supply-scenario',json={'product':'P001','delay_days':-1}).status_code==422
    assert client.get(path+'/model-evidence?scope=aggregate',headers={'X-Workspace-Key':'e'*32}).status_code==404
