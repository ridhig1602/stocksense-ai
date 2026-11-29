import csv
import hashlib
import io
import os
from datetime import date
from pathlib import Path
from typing import Annotated, Literal
from fastapi import APIRouter, Depends, Header, HTTPException, Query, UploadFile, File
from fastapi.responses import Response
from pydantic import BaseModel
from .ingestion import DataError, MAX_BYTES, read_file, preview
from .schema import FIELDS, ProcessOptions
from .preprocessing import preprocess
from .analytics import analytics, capabilities
from .repository import Repository
from .demo import generate_demo, SEED

router = APIRouter(prefix='/api/v1/data', tags=['Data workspace'])

def get_repository():
    return Repository(Path(os.getenv('STOCKSENSE_DATA_DIR', str(Path(__file__).resolve().parents[4]/'data'))))

def owner_key(x_workspace_key: Annotated[str, Header(pattern=r'^[a-f0-9]{32,64}$')]):
    return hashlib.sha256(x_workspace_key.encode()).hexdigest()

Repo = Annotated[Repository, Depends(get_repository)]
Owner = Annotated[str, Depends(owner_key)]

def load(repo, owner, identifier):
    try:
        return repo.get(owner,identifier)
    except KeyError:
        raise HTTPException(404,'Dataset not found in this local workspace.')

def parsed_original(repo, meta, sheet=None):
    return read_file(repo.original(meta), meta['name'], sheet)

def result_view(meta, result):
    return {'dataset':meta, 'summary':result['summary'], 'options':result['options'], 'capabilities':capabilities(result['records']), 'preview':result['records'][:20], 'issue_count':len(result['issues'])}

@router.get('/schema')
def schema():
    return {'fields':[{'id':field,'label':label,'aliases':aliases} for field,(label,aliases) in FIELDS.items()], 'minimum':'Map at least one measure: quantity, revenue, or inventory. All other fields unlock additional features.'}

@router.get('/sample')
def sample():
    return Response(generate_demo(),media_type='text/csv',headers={'Content-Disposition':'attachment; filename="stocksense-synthetic-commerce.csv"'})

@router.get('/datasets')
def datasets(repo:Repo, owner:Owner):
    return repo.list(owner)

@router.post('/upload',status_code=201)
async def upload(repo:Repo,owner:Owner,file:UploadFile=File(...)):
    content = await file.read(MAX_BYTES+1)
    await file.close()
    name = file.filename or 'dataset.csv'
    parsed = read_file(content,name)
    meta=repo.create(owner,name,content)
    return {'dataset':meta,**preview(parsed)}

@router.post('/demo',status_code=201)
def demo(repo:Repo,owner:Owner):
    content=generate_demo()
    meta=repo.create(owner,'synthetic-commerce.csv',content,synthetic=True)
    parsed=read_file(content,meta['name'])
    options=ProcessOptions(mapping=preview(parsed)['mapping'])
    result=preprocess(parsed,options)
    meta=repo.save(owner,meta['id'],result)
    return {**result_view(meta,result),'provenance':{'kind':'synthetic','seed':SEED,'period':'2025-01-01 through 2025-12-31','generator':'app/data/demo.py'}}

@router.get('/datasets/{identifier}/preview')
def dataset_preview(identifier:str,repo:Repo,owner:Owner,sheet:str|None=None):
    meta,_=load(repo,owner,identifier)
    return {'dataset':meta,**preview(parsed_original(repo,meta,sheet))}

@router.post('/datasets/{identifier}/validate')
def validate(identifier:str,options:ProcessOptions,repo:Repo,owner:Owner):
    meta,_=load(repo,owner,identifier)
    result=preprocess(parsed_original(repo,meta,options.sheet),options)
    return {**result_view(meta,result),'issues':result['issues'][:100]}

@router.post('/datasets/{identifier}/process')
def process(identifier:str,options:ProcessOptions,repo:Repo,owner:Owner):
    meta,_=load(repo,owner,identifier)
    result=preprocess(parsed_original(repo,meta,options.sheet),options)
    if not result['records']:
        raise DataError('No records remain under these choices. Review validation issues and mapping before saving.')
    meta=repo.save(owner,identifier,result)
    return result_view(meta,result)

@router.get('/datasets/{identifier}')
def dataset(identifier:str,repo:Repo,owner:Owner):
    meta,result=load(repo,owner,identifier)
    if result is None:
        return {'dataset':meta}
    return result_view(meta,result)

@router.get('/datasets/{identifier}/issues')
def issues(identifier:str,repo:Repo,owner:Owner,kind:str|None=None,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100)):
    _,result=load(repo,owner,identifier)
    if not result:
        raise HTTPException(409,'Process the dataset before viewing its saved quality report.')
    values=result['issues']
    if kind:
        values=[issue for issue in values if issue['kind']==kind]
    return {'rows':values[(page-1)*page_size:page*page_size],'total':len(values),'page':page,'page_size':page_size}

@router.get('/datasets/{identifier}/records')
def records(identifier:str,repo:Repo,owner:Owner,page:int=Query(1,ge=1),page_size:int=Query(20,ge=1,le=100),search:str=Query('',max_length=100),sort:str|None=None,descending:bool=False):
    _,result=load(repo,owner,identifier)
    if not result:
        raise HTTPException(409,'Process the dataset before viewing normalized records.')
    rows=result['records']
    if search:
        rows=[row for row in rows if any(search.lower() in str(value).lower() for value in row.values() if value is not None)]
    if sort:
        # Missing values sort last in both directions; do not evaluate user expressions.
        nonnull=[row for row in rows if row.get(sort) is not None]
        nulls=[row for row in rows if row.get(sort) is None]
        rows=sorted(nonnull,key=lambda row:row[sort],reverse=descending)+nulls
    return {'rows':rows[(page-1)*page_size:page*page_size],'total':len(rows),'page':page,'page_size':page_size}

@router.get('/datasets/{identifier}/analytics')
def analysis(identifier:str,repo:Repo,owner:Owner,start:date|None=None,end:date|None=None,product:str|None=Query(None,max_length=200),category:str|None=Query(None,max_length=200),grain:Literal['daily','weekly','monthly']='monthly'):
    meta,result=load(repo,owner,identifier)
    if not result:
        raise HTTPException(409,'Validate and process this dataset before exploring analytics.')
    return {'dataset':meta,**analytics(result['records'],result['options'],start.isoformat() if start else None,end.isoformat() if end else None,product,category,grain)}

def csv_bytes(rows):
    output=io.StringIO()
    columns=list(dict.fromkeys(key for row in rows for key in row))
    writer=csv.DictWriter(output,fieldnames=columns)
    writer.writeheader()
    for row in rows:
        safe={key:("'"+value if isinstance(value,str) and value.lstrip().startswith(('=','+','-','@','\t','\r')) else value) for key,value in row.items()}
        writer.writerow(safe)
    return output.getvalue().encode('utf-8-sig')

@router.get('/datasets/{identifier}/export')
def export(identifier:str,repo:Repo,owner:Owner,kind:Literal['processed','original','excluded','issues','summary']='processed'):
    meta,result=load(repo,owner,identifier)
    if kind=='original':
        return Response(repo.original(meta),media_type='application/octet-stream',headers={'Content-Disposition':f'attachment; filename="original{meta["suffix"]}"','Cache-Control':'no-store'})
    if not result:
        raise HTTPException(409,'Process this dataset before exporting.')
    if kind=='summary':
        import json
        evidence={'dataset':meta,'summary':result['summary'],'options':result['options'],'capabilities':capabilities(result['records'])}
        return Response(json.dumps(evidence,indent=2),media_type='application/json',headers={'Content-Disposition':'attachment; filename="preprocessing-summary.json"','Cache-Control':'no-store'})
    rows=result['records'] if kind=='processed' else result[kind]
    return Response(csv_bytes(rows),media_type='text/csv',headers={'Content-Disposition':f'attachment; filename="{kind}-dataset.csv"','Cache-Control':'no-store'})

@router.delete('/datasets/{identifier}',status_code=204)
def delete(identifier:str,repo:Repo,owner:Owner):
    load(repo,owner,identifier)
    repo.delete(owner,identifier)
