"""Infrastructure and bounded data APIs for local and explicitly enabled demos."""
from typing import Literal
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    environment: Literal['local', 'test', 'production'] = 'local'
    # Accept both Render's simple URL field and the JSON-list format used by .env files.
    cors_origins: str = 'http://localhost:3000,http://127.0.0.1:3000'
    enable_data: bool = False
    model_config = SettingsConfigDict(env_prefix='STOCKSENSE_', env_file='.env', extra='ignore')

    @property
    def cors_origin_list(self) -> list[str]:
        value = self.cors_origins.strip()
        if value.startswith('['):
            import json
            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return [str(origin).strip() for origin in parsed if str(origin).strip()]
            except json.JSONDecodeError:
                pass
        return [origin.strip() for origin in value.split(',') if origin.strip()]

class HealthResponse(BaseModel):
    status: Literal['ok'] = 'ok'
    service: str = 'stocksense-api'
    version: str = '0.1.0'
    environment: str

settings = Settings()
app = FastAPI(title='StockSense AI API', version='0.1.0', description='Local business intelligence: ingestion, analytics, chronological ML forecasts, inventory, scenarios and reports.')
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=False, allow_methods=['GET','POST','DELETE'], allow_headers=['Content-Type','X-Workspace-Key'], expose_headers=['Content-Disposition'])

@app.get('/api/v1/health', response_model=HealthResponse, tags=['System'])
def health() -> HealthResponse:
    return HealthResponse(environment=settings.environment)


from fastapi.responses import JSONResponse
from app.data.routes import router as data_router
from app.data.ingestion import DataError, MAX_BYTES

app.include_router(data_router)

@app.exception_handler(DataError)
async def dataset_error(request: Request, exc: DataError):
    return JSONResponse(status_code=422, content={'detail':str(exc)})

@app.middleware('http')
async def local_data_boundary(request: Request, call_next):
    if request.url.path.startswith('/api/v1/data'):
        if settings.environment == 'production' and not settings.enable_data:
            return JSONResponse(status_code=503, content={'detail':'Data endpoints are disabled in production unless explicitly enabled for this demo.'})
        length = request.headers.get('content-length')
        if length and (not length.isdigit() or int(length) > MAX_BYTES + 256 * 1024):
            return JSONResponse(status_code=413, content={'detail':'Request exceeds the 10 MiB upload limit.'})
    response = await call_next(request)
    if request.url.path.startswith('/api/v1/data'):
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Content-Type-Options'] = 'nosniff'
    return response

from app.intelligence.routes import router as intelligence_router
app.include_router(intelligence_router)

from app.body_limit import DataBodyLimitMiddleware
app.add_middleware(DataBodyLimitMiddleware, limit=MAX_BYTES + 256 * 1024)
