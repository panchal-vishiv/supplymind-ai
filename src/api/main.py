from fastapi import FastAPI

from src.api.routes import router

app = FastAPI(
    title="SupplyMind AI",
    description="LangGraph based multi agent AI platform for supply chain analytics",
    version="1.0.0",
)

app.include_router(router)
