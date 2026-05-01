from __future__ import annotations

from llm_client import chat_json
from reddit_client import fetch_top_comments, search_posts
from schemas import Post, PostUnderstanding, ReferenceAnalysis

MIN_SCORE = 50
MAX_REFERENCES = 8

DEFAULT_PATTERNS = [
    "crowd-voice summary",
    "reversal",
    "pointed question",
    "precision roast",
    "absurd literalization",
    "witty understatement",
    "empathetic response",
]

PATTERN_CLASSIFY_PROMPT = """\
Classify each comment into one of these interaction patterns:
- crowd-voice summary: Says what many readers are thinking
- reversal: Starts expected, then flips the frame
- pointed question: Exposes a tension via a question
- precision roast: Targets behavior/situation, not identity
- absurd literalization: Treats a metaphor as literal for humor
- witty understatement: Compresses amusement into a short reaction
- empathetic response: Validates emotion or shared struggle

Return a JSON object: {"patterns": ["pattern for comment 1", "pattern for comment 2", ...]}
Only return the JSON, nothing else."""


def build_queries(understanding: PostUnderstanding) -> list[str]:
    j = understanding.model_judgments
    topic = j.get("topic", "")
    tone = j.get("tone", "")
    tensions = j.get("tension_points", [])
    keyword = tensions[0][:60] if tensions else topic
    return [
        f"{topic} reddit comments",
        f"{keyword} discussion",
        f"{topic} {tone} viral comment",
    ]


def _fetch_reddit_comments(queries: list[str]) -> list[dict]:
    seen_ids = set()
    all_comments = []

    for query in queries:
        posts = search_posts(query, limit=3)
        for post in posts[:2]:
            comments = fetch_top_comments(post["id"], limit=10)
            for c in comments:
                cid = c["permalink"]
                if cid in seen_ids:
                    continue
                seen_ids.add(cid)
                all_comments.append({**c, "source_post_title": post["title"], "source_url": post["url"]})

    return all_comments


def _filter_high_engagement(comments: list[dict]) -> list[dict]:
    qualified = [c for c in comments if c["score"] >= MIN_SCORE and len(c.get("body", "")) > 10]
    qualified.sort(key=lambda c: c["score"] + c.get("reply_count", 0) * 10, reverse=True)
    return qualified[:MAX_REFERENCES]


def _classify_patterns(references: list[dict]) -> list[str]:
    texts = [r["text"] for r in references]
    user_msg = "Comments to classify:\n" + "\n".join(f"{i+1}. {t[:200]}" for i, t in enumerate(texts))
    try:
        result = chat_json([
            {"role": "system", "content": PATTERN_CLASSIFY_PROMPT},
            {"role": "user", "content": user_msg},
        ])
        patterns = result.get("patterns", [])
        if len(patterns) == len(references):
            return patterns
    except Exception:
        pass
    return [DEFAULT_PATTERNS[i % len(DEFAULT_PATTERNS)] for i in range(len(references))]


def analyze_references(post: Post, understanding: PostUnderstanding) -> ReferenceAnalysis:
    queries = build_queries(understanding)

    # Try real Reddit retrieval
    raw_comments = _fetch_reddit_comments(queries)
    top_comments = _filter_high_engagement(raw_comments)

    if top_comments:
        selected = [
            {
                "id": f"reddit-{i}",
                "source": c["source_url"],
                "text": c["body"][:500],
                "score": c["score"],
                "reply_count": c.get("reply_count", 0),
                "why_selected": f"Score {c['score']} from '{c['source_post_title'][:80]}'",
                "pattern_extracted": "",
                "risk_notes": "Requires originality check before pattern reuse.",
            }
            for i, c in enumerate(top_comments, 1)
        ]
        patterns = _classify_patterns(selected)
        for ref, pattern in zip(selected, patterns):
            ref["pattern_extracted"] = pattern
        extracted_patterns = list(dict.fromkeys(patterns))
        evidence_quality = "fresh"

    elif post.existing_comments:
        selected = [
            {
                "id": f"existing-{i}",
                "source": post.source_url,
                "text": comment,
                "why_selected": "Provided with the post; Reddit retrieval returned no results.",
                "pattern_extracted": DEFAULT_PATTERNS[(i - 1) % len(DEFAULT_PATTERNS)],
                "risk_notes": "Requires originality check before pattern reuse.",
            }
            for i, comment in enumerate(post.existing_comments[:5], 1)
        ]
        evidence_quality = "saved"

    else:
        selected = [
            {
                "id": "fallback-pattern-library",
                "source": "internal pattern library",
                "text": "",
                "why_selected": "No Reddit results and no existing comments available.",
                "pattern_extracted": "use pattern categories without copying wording",
                "risk_notes": "Evidence degraded; do not claim fresh Reddit validation.",
            }
        ]
        evidence_quality = "degraded"

    return ReferenceAnalysis(
        post_id=post.id,
        queries=queries,
        retrieval_rationale="Queries combine LLM-derived topic, tone, and tension points to find similar high-engagement Reddit discussions.",
        selected_references=selected,
        success_patterns=extracted_patterns if top_comments else DEFAULT_PATTERNS,
        evidence_quality=evidence_quality,
    )
