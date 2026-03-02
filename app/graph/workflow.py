from __future__ import annotations
from langgraph.graph import StateGraph, START, END
from app.core.logging import new_trace_id
from app.graph.state import GraphState, InvestigationReport
from app.agents.negative_news_agent import run_negative_news
from app.agents.aml_agent import run_aml_risk


def node_negative_news(state: GraphState) -> dict:
    res = run_negative_news(state.request)
    return {"negative_news": res}


def node_aml(state: GraphState) -> dict:
    res = run_aml_risk(state.request)
    return {"aml": res}


def node_supervisor_finalize(state: GraphState) -> dict:
    nn = state.negative_news
    aml = state.aml

    # fuse risk (POC policy)
    risk_score = int(round((aml.risk_score if aml else 0) * 0.7))
    reasons = []
    evidence = []

    if nn:
        evidence.extend(nn.hits[:5])
        if nn.overall_adverse_media_risk == "HIGH":
            risk_score += 20
            reasons.append("Adverse media risk HIGH based on news title keyword signals.")
        elif nn.overall_adverse_media_risk == "MED":
            risk_score += 10
            reasons.append("Adverse media risk MED based on news title keyword signals.")

    if aml:
        reasons.extend([f"{s['type']}: {s['detail']}" for s in aml.signals])
        if aml.limitations:
            reasons.extend([f"Limitations: {x}" for x in aml.limitations])

    risk_score = max(0, min(100, risk_score))

    if risk_score >= 75:
        risk_level = "HIGH"
        decision = "HUMAN_REVIEW"
    elif risk_score >= 45:
        risk_level = "MED"
        decision = "EDD"
    else:
        risk_level = "LOW"
        decision = "MONITOR" if evidence else "CLEAR"

    report = InvestigationReport(
        trace_id=state.trace_id,
        entity={
            "name": state.request.name,
            "entity_type": state.request.entity_type,
            "country": state.request.country,
            "dob_or_incorp": state.request.dob_or_incorp,
            "aliases": state.request.aliases,
        },
        risk_level=risk_level,
        risk_score=risk_score,
        decision=decision,
        reasons=reasons[:12],
        evidence=evidence[:10],
        agent_outputs={
            "negative_news": nn.model_dump() if nn else None,
            "aml": aml.model_dump() if aml else None,
        },
    )

    return {"report": report}


def build_graph():
    g = StateGraph(GraphState)

    g.add_node("negative_news", node_negative_news)
    g.add_node("aml", node_aml)
    g.add_node("finalize", node_supervisor_finalize)

    # fan-out in parallel
    g.add_edge(START, "negative_news")
    g.add_edge(START, "aml")

    # fan-in (finalize runs after both have produced outputs)
    g.add_edge("negative_news", "finalize")
    g.add_edge("aml", "finalize")

    g.add_edge("finalize", END)
    return g.compile()


def run_investigation(request_model) -> InvestigationReport:
    trace_id = new_trace_id()
    graph = build_graph()
    out = graph.invoke({"trace_id": trace_id, "request": request_model})
    return out["report"]
