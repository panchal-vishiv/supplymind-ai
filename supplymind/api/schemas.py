from typing import Any

from pydantic import BaseModel, Field, StrictBool


class ExecutiveReport(BaseModel):
    executive_summary: str

    key_findings: list[str]

    business_insights: list[str]

    recommendations: list[str]

    risks: list[str]


class QueryRequest(BaseModel):
    context: str = Field(default="", max_length=3000)
    question: str = Field(min_length=1, max_length=1500, pattern=r"\S")


class QueryResponse(BaseModel):
    success: bool

    agent: str | None = None

    answer: str | None = None

    report: ExecutiveReport | None = None

    sql: str | None = None

    results: list[dict[str, Any]] | None = None

    row_count: int | None = None

    error: str | None = None
    sources: list[dict] | None = None
    run_id: str | None = None
    approval_id: str | None = None
    attempt: int | None = None


class Decision(BaseModel):
    run_id: str = Field(pattern="^[a-f0-9]{48}$")
    approval_id: str
    approve: StrictBool
