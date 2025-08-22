# Optional: only if you have access to X API
import os
import httpx

BASE = "https://api.twitter.com/2"

def _headers():
    tok = os.getenv("X_BEARER_TOKEN")
    if not tok:
        raise RuntimeError("X_BEARER_TOKEN missing")
    return {"Authorization": f"Bearer {tok}"}

def search_recent(query: str, max_results: int = 50):
    """Search recent tweets using official X API (requires access).
    Returns list[dict] aligned with other connectors.
    """
    params = {
        "query": query,
        "max_results": min(max_results, 100),
        "tweet.fields": "author_id,created_at,lang",
    }
    r = httpx.get(f"{BASE}/tweets/search/recent", params=params, headers=_headers(), timeout=30)
    r.raise_for_status()
    data = r.json().get("data", [])
    out = []
    for t in data:
        out.append({
            "id": f"x_{t['id']}",
            "source": "x",
            "author": t.get("author_id", "unknown"),
            "text": t.get("text", ""),
            "permalink": f"https://twitter.com/i/web/status/{t['id']}",
            "created_utc": 0.0
        })
    return out
