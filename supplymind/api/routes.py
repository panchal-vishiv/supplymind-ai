import os

from fastapi import APIRouter, HTTPException, Request, UploadFile
from pypdf.errors import PyPdfError

from supplymind.supervisor.orchestrator import StaleApproval

from .schemas import Decision, QueryRequest, QueryResponse

router = APIRouter()


@router.get("/dashboard")
def dashboard(request: Request):
    return request.app.state.db.dashboard()


@router.post("/query", response_model=QueryResponse, response_model_exclude_none=True)
def query(body: QueryRequest, request: Request):
    if os.getenv("SUPPLYMIND_DEMO") != "1" and not os.getenv("OPENROUTER_API_KEY"):
        raise HTTPException(
            503, "Set OPENROUTER_API_KEY in .env and restart the server."
        )
    return request.app.state.workflow.run(body.question, body.context)


@router.post(
    "/approval", response_model=QueryResponse, response_model_exclude_none=True
)
def decide(body: Decision, request: Request):
    try:
        return request.app.state.workflow.resume(**body.model_dump())
    except StaleApproval:
        raise HTTPException(409, "Approval expired or already used.")


@router.get("/documents")
def documents(request: Request):
    return request.app.state.library.catalog()


@router.post("/documents", status_code=201)
def upload(file: UploadFile, request: Request):
    data = file.file.read(10_000_001)
    if len(data) > 10_000_000:
        raise HTTPException(413, "PDF exceeds 10 MB.")
    try:
        request.app.state.library.change(file.filename, data)
    except (PyPdfError, ValueError, TypeError, KeyError):
        raise HTTPException(
            400, "Use a unique, simple filename and a readable text PDF."
        )
    return {"name": file.filename}


@router.delete("/documents/{name}")
def delete(name: str, request: Request):
    try:
        request.app.state.library.change(name)
    except ValueError:
        raise HTTPException(400, "Invalid file name.")
    return {"name": name}


@router.get("/mode")
def mode():
    return {"demo": os.getenv("SUPPLYMIND_DEMO") == "1"}


@router.get("/metrics")
def metrics():
    from supplymind.metrics import dashboard

    return dashboard()


@router.post("/query/stream")
def stream(body: QueryRequest, request: Request):
    import json
    from fastapi.responses import StreamingResponse

    if os.getenv("SUPPLYMIND_DEMO") != "1" and not os.getenv("OPENROUTER_API_KEY"):
        raise HTTPException(
            503, "Set OPENROUTER_API_KEY in .env and restart the server."
        )

    def events():
        try:
            for event in request.app.state.workflow.stream(body.question, body.context):
                yield json.dumps(event) + "\n"
        except Exception as error:
            status = getattr(error, "status_code", None)
            detail = {
                429: "Model rate limit reached. Wait before retrying.",
                401: "Check the configured API key.",
                402: "Insufficient provider credits.",
                404: "Check model access and provider URL.",
            }.get(status, "Request failed. Check model, database or index settings.")
            yield json.dumps({"result": {"success": False, "error": detail}}) + "\n"

    return StreamingResponse(
        events(),
        media_type="application/x-ndjson",
        headers={"X-Accel-Buffering": "no", "Cache-Control": "no-store"},
    )
