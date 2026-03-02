from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field


class Transaction(BaseModel):
    timestamp: str | None = None
    amount: float
    currency: str = "USD"
    counterparty_country: str | None = None
    channel: str | None = None


class InvestigationRequest(BaseModel):
    entity_type: Literal["person", "org"] = "person"
    name: str
    country: str | None = None
    dob_or_incorp: str | None = None
    aliases: list[str] = Field(default_factory=list)
    transactions: list[Transaction] = Field(default_factory=list)


class NegativeNewsResult(BaseModel):
    overall_adverse_media_risk: Literal["LOW", "MED", "HIGH"] = "LOW"
    confidence: float = 0.0
    queries_used: list[str] = Field(default_factory=list)
    hits: list[dict[str, Any]] = Field(default_factory=list)  # {title, link, published, source}


class AMLRiskResult(BaseModel):
    overall_transaction_risk: Literal["LOW", "MED", "HIGH"] = "LOW"
    risk_score: int = 0  # 0-100
    signals: list[dict[str, Any]] = Field(default_factory=list)
    confidence: float = 0.5
    limitations: list[str] = Field(default_factory=list)


class InvestigationReport(BaseModel):
    trace_id: str
    entity: dict[str, Any]
    risk_level: Literal["LOW", "MED", "HIGH"]
    risk_score: int
    decision: Literal["CLEAR", "MONITOR", "EDD", "HUMAN_REVIEW"]
    reasons: list[str]
    evidence: list[dict[str, Any]]
    agent_outputs: dict[str, Any]


class GraphState(BaseModel):
    trace_id: str
    request: InvestigationRequest

    negative_news: NegativeNewsResult | None = None
    aml: AMLRiskResult | None = None

    report: InvestigationReport | None = None
