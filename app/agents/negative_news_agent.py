from __future__ import annotations
from app.connectors.news_rss import google_news_rss
from app.graph.state import InvestigationRequest, NegativeNewsResult


RISK_KEYWORDS = [
    "money laundering", "fraud", "bribery", "corruption", "terror financing",
    "sanctions evasion", "tax evasion", "embezzlement", "scam", "ponzi"
]


def run_negative_news(request: InvestigationRequest) -> NegativeNewsResult:
    base = request.name
    alias_part = " OR ".join([request.name] + request.aliases[:3])

    queries = [
        f'("{base}" OR {alias_part})',
        f'("{base}" OR {alias_part}) AND (fraud OR "money laundering" OR corruption)',
        f'("{base}" OR {alias_part}) AND (sanctions OR "terror financing" OR bribery)',
    ]

    hits = []
    for q in queries:
        hits.extend(google_news_rss(q, max_items=5))

    # crude de-dup by link
    seen = set()
    deduped = []
    for h in hits:
        link = h.get("link")
        if not link or link in seen:
            continue
        seen.add(link)
        deduped.append(h)

    # naive scoring by keyword presence in titles
    keyword_hits = 0
    for h in deduped:
        title = (h.get("title") or "").lower()
        if any(k in title for k in [kw.lower() for kw in RISK_KEYWORDS]):
            keyword_hits += 1

    if keyword_hits >= 3:
        risk = "HIGH"
        conf = 0.80
    elif keyword_hits >= 1:
        risk = "MED"
        conf = 0.60
    else:
        risk = "LOW"
        conf = 0.40 if deduped else 0.20

    return NegativeNewsResult(
        overall_adverse_media_risk=risk,
        confidence=conf,
        queries_used=queries,
        hits=deduped[:10],
    )
