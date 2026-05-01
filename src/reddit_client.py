from __future__ import annotations

import time
import requests

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": "viral-comment-system/1.0 (research project)"})
_TIMEOUT = 15
_REQUEST_GAP = 1.5
_last_request_time = 0.0


def _rate_limit():
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < _REQUEST_GAP:
        time.sleep(_REQUEST_GAP - elapsed)
    _last_request_time = time.time()


def search_posts(query: str, limit: int = 5) -> list[dict]:
    _rate_limit()
    try:
        resp = _SESSION.get(
            "https://www.reddit.com/search.json",
            params={"q": query, "sort": "relevance", "limit": limit, "t": "year"},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        children = resp.json().get("data", {}).get("children", [])
        return [
            {
                "id": c["data"]["id"],
                "title": c["data"].get("title", ""),
                "subreddit": c["data"].get("subreddit", ""),
                "score": c["data"].get("score", 0),
                "num_comments": c["data"].get("num_comments", 0),
                "url": f"https://www.reddit.com{c['data'].get('permalink', '')}",
            }
            for c in children
            if c.get("kind") == "t3"
        ]
    except Exception:
        return []


def fetch_top_comments(post_id: str, limit: int = 10) -> list[dict]:
    _rate_limit()
    try:
        resp = _SESSION.get(
            f"https://www.reddit.com/comments/{post_id}.json",
            params={"sort": "top", "limit": limit},
            timeout=_TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        if len(data) < 2:
            return []
        children = data[1].get("data", {}).get("children", [])
        results = []
        for c in children:
            if c.get("kind") != "t1":
                continue
            d = c["data"]
            replies_data = d.get("replies")
            reply_count = 0
            if isinstance(replies_data, dict):
                reply_count = len(replies_data.get("data", {}).get("children", []))
            results.append({
                "body": d.get("body", ""),
                "score": d.get("score", 0),
                "reply_count": reply_count,
                "author": d.get("author", ""),
                "permalink": f"https://www.reddit.com{d.get('permalink', '')}",
            })
        return results
    except Exception:
        return []
