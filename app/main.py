from fastapi import FastAPI

api = FastAPI(title="LexAsk", version="v1.0")

# GET, POST, PUT, DELETE
@api.get('/')
def index():
    return {"message": "Hello World"}

@api.get('/health')
async def health():
    return {"status": "OK"}