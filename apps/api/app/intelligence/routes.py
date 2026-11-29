from typing import Literal
from fastapi import APIRouter, Query
from fastapi.responses import Response
from pydantic import BaseModel, Field, ConfigDict
from app.data.routes import Repo, Owner, load, csv_bytes
from app.data.ingestion import DataError
from .engine import products, forecast, inventory, scenario, copilot, QUESTIONS, supply_scenario
from .reports import report_data, make_pdf
from .providers import provider
from .models import ModelStore

router=APIRouter(prefix='/api/v1/data/datasets',tags=['Business intelligence'])
def processed(repo,owner,identifier):
    meta,result=load(repo,owner,identifier)
    if result is None:raise DataError('Review and process this dataset in Data Studio first.')
    return meta,result

@router.get('/{identifier}/intelligence')
def catalog(identifier:str,repo:Repo,owner:Owner):
    meta,result=processed(repo,owner,identifier)
    ids=products(result['records'])
    return {'supports_aggregate':True,'dataset':meta,'products':ids[:1000],'product_count':len(ids),'questions':QUESTIONS,'unit':result['options']['unit'],'currency':result['options']['currency']}

@router.get('/{identifier}/forecast')
def prediction(identifier:str,repo:Repo,owner:Owner,product:str|None=Query(None,max_length=200),horizon:int=Query(30,ge=1,le=90),scope:Literal['product','aggregate']='product'):
    meta,result=processed(repo,owner,identifier)
    if scope=='product' and not product:raise DataError('Choose a product, or use scope=aggregate.')
    return forecast(result['records'],product,horizon,ModelStore(repo,owner,identifier,meta),scope)

@router.get('/{identifier}/inventory')
def stock(identifier:str,repo:Repo,owner:Owner,service:float=Query(.95,ge=.5,le=.999),lead:int=Query(7,ge=0,le=365),review:int=Query(14,ge=1,le=90),slow_days:int=Query(90,ge=7,le=730)):
    meta,result=processed(repo,owner,identifier)
    return inventory(result['records'],service,lead,review,ModelStore(repo,owner,identifier,meta),slow_days)

class ScenarioRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    product:str|None=Field(None,max_length=200)
    demand_pct:float=Field(0,ge=-100,le=200)
    price_pct:float=Field(0,ge=-100,le=200)
    cost_pct:float=Field(0,ge=-100,le=200)

@router.post('/{identifier}/scenario')
def simulate(identifier:str,body:ScenarioRequest,repo:Repo,owner:Owner):
    _,result=processed(repo,owner,identifier)
    return scenario(result['records'],result['options'],**body.model_dump())

class Question(BaseModel):
    question:str=Field(min_length=1,max_length=500)
    product:str|None=Field(None,max_length=200)

@router.post('/{identifier}/copilot')
def ask(identifier:str,body:Question,repo:Repo,owner:Owner):
    meta,result=processed(repo,owner,identifier)
    return {**provider.answer(result['records'],result['options'],result['summary'],body.question,body.product,ModelStore(repo,owner,identifier,meta)),'questions':QUESTIONS}

@router.get('/{identifier}/report')
def report(identifier:str,repo:Repo,owner:Owner,format:Literal['pdf','csv']='pdf',product:str|None=Query(None,max_length=200)):
    meta,result=processed(repo,owner,identifier)
    data=report_data(meta,result,product,ModelStore(repo,owner,identifier,meta))
    if format=='pdf':content=make_pdf(data);media='application/pdf'
    else:
        rows=[{'section':'executive','metric':k,'value':v,'currency':result['options']['currency'],'synthetic':meta['synthetic']} for k,v in data['statistics']['kpis'].items()]
        rows += [{'section':'inventory',**r} for r in data['inventory']['rows']]
        rows += [{'section':'assumptions','metric':k,'value':v} for k,v in data['inventory']['assumptions'].items()]
        rows += [{'section':'provenance','metric':'original_sha256','value':meta['sha256']}, {'section':'methodology','metric':'inventory','value':data['inventory']['methodology']}]
        rows += [{'section':'coverage','metric':k,'value':v} for k,v in data['statistics']['coverage'].items()]
        if data['forecast']:rows += [{'section':'forecast','product':product,**r} for r in data['forecast']['forecast']]
        content=csv_bytes(rows);media='text/csv'
    return Response(content,media_type=media,headers={'Content-Disposition':f'attachment; filename="stocksense-business-summary.{format}"'})


class SupplyScenarioRequest(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    product:str=Field(min_length=1,max_length=200)
    demand_pct:float=Field(0,ge=-100,le=200)
    delay_days:int=Field(0,ge=0,le=365)
    replenishment_qty:float=Field(0,ge=0,le=1e12)
    lead:int=Field(7,ge=0,le=365)
    review:int=Field(14,ge=1,le=90)

@router.post('/{identifier}/supply-scenario')
def supply_simulation(identifier:str,body:SupplyScenarioRequest,repo:Repo,owner:Owner):
    meta,result=processed(repo,owner,identifier)
    return supply_scenario(result['records'],**body.model_dump(),artifact_store=ModelStore(repo,owner,identifier,meta))

@router.get('/{identifier}/model-evidence')
def model_evidence(identifier:str,repo:Repo,owner:Owner,product:str|None=Query(None,max_length=200),scope:Literal['product','aggregate']='product',horizon:int=Query(30,ge=1,le=90)):
    """Download persisted comparison, split metadata, all model predictions and future estimates."""
    import json
    result=prediction(identifier,repo,owner,product,horizon,scope)
    return Response(json.dumps(result,indent=2,allow_nan=False),media_type='application/json',headers={'Content-Disposition':'attachment; filename="stocksense-model-evidence.json"'})
