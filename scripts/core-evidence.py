"""Reproducible synthetic evidence and locally persisted models; no real-world claims."""
import sys,json,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'apps/api'))
from app.data.demo import generate_demo
from app.data.ingestion import read_file,preview
from app.data.preprocessing import preprocess
from app.data.schema import ProcessOptions
from app.data.analytics import analytics
from app.data.repository import Repository
from app.intelligence.models import ModelStore
from app.intelligence.engine import forecast,inventory,supply_scenario
folder=ROOT/'docs/core-evidence';folder.mkdir(parents=True,exist_ok=True)
repo=Repository(ROOT/'data/core-evidence');owner='local-synthetic-evidence'
raw=generate_demo();parsed=read_file(raw,'synthetic-commerce.csv');result=preprocess(parsed,ProcessOptions(mapping=preview(parsed)['mapping']))
existing=repo.list(owner)
if existing:meta=existing[0]
else:
    meta=repo.create(owner,'synthetic-commerce.csv',raw,True);meta=repo.save(owner,meta['id'],result)
if meta['sha256']!=hashlib.sha256(raw).hexdigest():raise RuntimeError('Demo changed: use a fresh evidence directory to preserve provenance.')
store=ModelStore(repo,owner,meta['id'],meta)
outputs={'provenance':{'kind':'Synthetic demonstration; not real-world evaluation','seed':20261129,'sha256':meta['sha256'],'model_artifacts':'data/core-evidence/catalog.sqlite3 (private, locally generated joblib BLOBs)'},'preprocessing':{'summary':result['summary'],'options':result['options']},'eda':analytics(result['records'],result['options'])}
outputs['product-forecast']=forecast(result['records'],'P001',90,store)
outputs['aggregate-forecast']=forecast(result['records'],None,90,store,scope='aggregate')
outputs['inventory']=inventory(result['records'],artifact_store=store)
outputs['supply-scenario']=supply_scenario(result['records'],'P001',demand_pct=20,delay_days=5,replenishment_qty=100,artifact_store=store)
for name,value in outputs.items():(folder/f'{name}.json').write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
for name in ['product-forecast','aggregate-forecast']:
    value=outputs[name]
    print(json.dumps({'scope':value['scope'],'selected_model':value['model'],'test':value['test_metrics'],'cached':value['cache_hit']}))
