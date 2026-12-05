from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from rag import answer

app = FastAPI(title="Pipeline Ops Copilot", version="0.1.0")

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    k: int = Field(default=4, ge=1, le=10)

class Source(BaseModel):
    source: str
    section: str
    distance: float
    text: str

class AskResponse(BaseModel):
    answer: str
    sources: list[Source]

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    try:
        text, hits = answer(req.question, k=req.k)
    except Exception as e:
        raise HTTPException(status_code=502, detail="LLM call failed: {e}")
    return AskResponse(answer=text, sources=[Source(**h) for h in hits])