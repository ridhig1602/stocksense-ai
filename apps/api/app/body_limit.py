"""Bound data request bodies before multipart parsing, including chunked requests."""
from starlette.responses import JSONResponse

class DataBodyLimitMiddleware:
    def __init__(self, app, limit):
        self.app, self.limit = app, limit

    async def __call__(self, scope, receive, send):
        if scope['type']!='http' or not scope['path'].startswith('/api/v1/data') or scope['method'] not in ('POST','PUT','PATCH'):
            return await self.app(scope,receive,send)
        chunks=[];size=0
        while True:
            message=await receive()
            if message['type']=='http.disconnect':return
            chunk=message.get('body',b'');size+=len(chunk)
            if size>self.limit:
                response=JSONResponse({'detail':'Request exceeds the 10 MiB upload limit.'},status_code=413,headers={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'})
                return await response(scope,receive,send)
            chunks.append(chunk)
            if not message.get('more_body',False):break
        body=b''.join(chunks);del chunks
        delivered=False
        async def replay():
            nonlocal delivered
            if not delivered:
                delivered=True
                return {'type':'http.request','body':body,'more_body':False}
            return await receive()
        await self.app(scope,replay,send)
