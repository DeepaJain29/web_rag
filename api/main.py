from fastapi import FastAPI
from pydantic import BaseModel
from core.orchestrator import Pipeline

app = FastAPI()
pipeline = Pipeline()

class RequestModel(BaseModel):
    domain: str
    datapoints: list[str]
    query: str
    max_depth: int = 2
    max_pages: int = 15

@app.get("/")
def read_root():
    return {"status": "online", "message": "Domain Intel RAG Analysis API is active."}

@app.post("/analyze")
async def analyze(req: RequestModel):
    # pipeline.run is now async, so we await it
    result = await pipeline.run(
        domain=req.domain,
        datapoints=req.datapoints,
        query=req.query,
        max_depth=req.max_depth,
        max_pages=req.max_pages
    )
    return result