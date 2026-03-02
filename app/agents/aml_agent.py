from __future__ import annotations
from app.graph.state import InvestigationRequest, AMLRiskResult


HIGH_RISK_COUNTRIES = {"IR", "KP", "SY", "MM"}  # demo-only list


def run_aml_risk(request: InvestigationRequest) -> AMLRiskResult:
    score = 10
    signals = []
    limitations = []

    # Country signal (POC heuristic)
    if request.country:
        if request.country.upper() in HIGH_RISK_COUNTRIES:
            score += 25
            signals.append({"type": "geo_risk", "detail": f"High-risk country={request.country}"})
    else:
        limitations.append("Missing customer country; geo risk not assessed.")

    txs = request.transactions or []
    total_amount = sum(t.amount for t in txs) if txs else 0.0

    if txs:
        if total_amount >= 100000:
            score += 25
            signals.append({"type": "high_volume", "detail": f"Total amount={total_amount:.2f}"})
        elif total_amount >= 25000:
            score += 15
            signals.append({"type": "moderate_volume", "detail": f"Total amount={total_amount:.2f}"})

        # structuring-like pattern: many transactions just under 10k
        near_threshold = [t for t in txs if 9000 <= t.amount < 10000]
        if len(near_threshold) >= 3:
            score += 25
            signals.append({"type": "structuring_indicator", "detail": f"{len(near_threshold)} txs in 9k-10k band"})

        # corridor signal
        hi_corridor = [t for t in txs if (t.counterparty_country or "").upper() in HIGH_RISK_COUNTRIES]
        if len(hi_corridor) >= 1:
            score += 15
            signals.append({"type": "corridor_risk", "detail": f"{len(hi_corridor)} txs with high-risk counterparty country"})
    else:
        limitations.append("No transactions provided; behavior analysis limited.")

    score = max(0, min(100, score))

    if score >= 70:
        level = "HIGH"
    elif score >= 40:
        level = "MED"
    else:
        level = "LOW"

    return AMLRiskResult(
        overall_transaction_risk=level,
        risk_score=score,
        signals=signals,
        confidence=0.65 if txs else 0.45,
        limitations=limitations,
    )
