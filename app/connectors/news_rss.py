from __future__ import annotations
import urllib.parse
import feedparser


def google_news_rss(query: str, max_items: int = 5) -> list[dict]:
    """
    Simple, keyless adverse media search via Google News RSS.
    Note: For enterprise, replace with paid providers / compliance-approved feeds.
    """
    q = urllib.parse.quote(query)
    url = f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"
    feed = feedparser.parse(url)

    results = []
    for entry in feed.entries[:max_items]:
        results.append(
            {
                "title": getattr(entry, "title", None),
                "link": getattr(entry, "link", None),
                "published": getattr(entry, "published", None),
                "source": getattr(getattr(entry, "source", None), "title", None),
            }
        )
    return results
