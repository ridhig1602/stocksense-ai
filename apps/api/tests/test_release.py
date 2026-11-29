from test_intelligence import client

def test_chunked_oversize_body_is_bounded_before_parsing(client):
    request=client.build_request('POST','/api/v1/data/upload',content=(b'x'*1024*1024 for _ in range(11)),headers={'content-type':'application/octet-stream'})
    assert 'content-length' not in request.headers
    response=client.send(request)
    assert response.status_code==413
    assert response.headers['cache-control']=='no-store'
    assert client.get('/api/v1/data/datasets').json()==[]

def test_report_trains_before_inventory_and_reuses_same_run(client):
    from app.data.routes import get_repository
    from app.main import app
    from app.intelligence.models import ModelStore
    from app.intelligence.reports import report_data
    import hashlib
    dataset=client.post('/api/v1/data/demo').json()['dataset'];identifier=dataset['id']
    repo=app.dependency_overrides[get_repository]()
    owner=hashlib.sha256(('c'*32).encode()).hexdigest()
    meta,result=repo.get(owner,identifier)
    report=report_data(meta,result,'P001',ModelStore(repo,owner,identifier,meta))
    stock=next(row for row in report['inventory']['rows'] if row['product']=='P001')
    assert stock['demand_method']==report['forecast']['model']
    assert abs(stock['forecast_daily']-report['forecast']['total']/30)<1e-6
    again=client.get(f'/api/v1/data/datasets/{identifier}/forecast?product=P001').json()
    assert again['cache_hit']
