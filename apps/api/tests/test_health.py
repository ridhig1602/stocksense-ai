from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health_contract():
    response = client.get('/api/v1/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok', 'service': 'stocksense-api', 'version': '0.1.0', 'environment': 'local'}

def test_openapi_contains_health():
    assert '/api/v1/health' in client.get('/openapi.json').json()['paths']

def test_cors_allowed_origin():
    response = client.options('/api/v1/health', headers={'Origin': 'http://localhost:3000', 'Access-Control-Request-Method': 'GET'})
    assert response.headers['access-control-allow-origin'] == 'http://localhost:3000'

def test_cors_rejects_unknown_origin():
    response = client.options('/api/v1/health', headers={'Origin': 'https://untrusted.example', 'Access-Control-Request-Method': 'GET'})
    assert response.status_code == 400
    assert 'access-control-allow-origin' not in response.headers

def test_unknown_route():
    assert client.get('/api/v1/sales').status_code == 404
