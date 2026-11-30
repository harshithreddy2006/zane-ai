from fastapi import FastAPI
from pydantic import BaseModel

from ..core.orchestrator import Orchestrator

app = FastAPI(title="Zane AI - Internship Assistant")

# Global orchestrator instance (singleton for the server lifetime)
_orchestrator = Orchestrator()

class ProcessRequest(BaseModel):
    user_input: str

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/process")
def process(request: ProcessRequest):
    """Receive a user query, run the full Zane AI pipeline, and return the JSON result."""
    return _orchestrator.handle_request(request.user_input)
