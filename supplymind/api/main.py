import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from langgraph.checkpoint.sqlite import SqliteSaver

from supplymind.agents.rag.retriever import RAGRetriever
from supplymind.agents.sql.executor import SQLExecutor
from supplymind.supervisor.orchestrator import Orchestrator

from .routes import router


@asynccontextmanager
async def lifespan(app):
    Path(".runtime").mkdir(exist_ok=True)
    with SqliteSaver.from_conn_string(".runtime/runs.db") as saver:
        app.state.db = SQLExecutor()
        app.state.library = RAGRetriever()
        app.state.workflow = Orchestrator(app.state.db, app.state.library, saver)
        try:
            yield
        finally:
            app.state.db.engine.dispose()


app = FastAPI(title="SupplyMind AI", lifespan=lifespan)


@app.exception_handler(Exception)
async def failed(request, exc):
    return JSONResponse(
        {"detail": "Operation failed. Check model, index and database configuration."},
        status_code=500,
    )


app.include_router(router)
app.mount("/", StaticFiles(directory="frontend", html=True))


@app.middleware("http")
async def same_origin(request, call_next):
    origin = request.headers.get("origin")
    if (
        request.method not in ("GET", "HEAD")
        and origin
        and origin != "https://" + os.getenv("CODEX_PREVIEW_HOST", "")
        and origin != str(request.base_url).rstrip("/")
    ):
        return JSONResponse(
            {"detail": "Cross-origin request blocked."}, status_code=403
        )
    return await call_next(request)
