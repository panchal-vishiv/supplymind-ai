from fastapi import APIRouter, HTTPException

from src.api.schemas import QueryRequest, QueryResponse
from src.supervisor.orchestrator import Orchestrator

router = APIRouter()

orchestrator = Orchestrator()


def clean_text(value):
    if isinstance(value, str):
        return " ".join(value.split())
    if isinstance(value, dict):
        return {k: clean_text(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean_text(v) for v in value]
    return value


@router.post("/query", response_model=QueryResponse)
def query(request: QueryRequest):
    try:
        response = orchestrator.run(request.question)
        response = clean_text(response)
        return QueryResponse(**response)

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )
