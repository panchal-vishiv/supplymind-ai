from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class ExecutiveReport(BaseModel):
    executive_summary: str

    key_findings: List[str]

    business_insights: List[str]

    recommendations: List[str]

    risks: List[str]


class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    success: bool

    agent: Optional[str] = None

    answer: Optional[str] = None

    report: Optional[ExecutiveReport] = None

    sql: Optional[str] = None

    results: Optional[List[Dict[str, Any]]] = None

    row_count: Optional[int] = None

    error: Optional[str] = None
