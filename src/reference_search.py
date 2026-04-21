from __future__ import annotations

from schemas import Post, PostUnderstanding, ReferenceAnalysis


DEFAULT_PATTERNS = [
    "crowd-voice summary",
    "reversal",
    "pointed question",
    "precision roast targeting behavior",
    "absurd literalization",
]


def build_queries(post: Post, understanding: PostUnderstanding) -> list[str]:
    topic = understanding.model_judgments["topic"]
    tone = understanding.model_judgments["tone"]
    return [
        f"site:reddit.com {topic} {tone} top comments",
        f"reddit {post.platform} similar discussion witty comments",
        f"{topic} viral comment patterns",
    ]


def analyze_references(post: Post, understanding: PostUnderstanding) -> ReferenceAnalysis:
    queries = build_queries(post, understanding)
    selected_references = []

    for index, comment in enumerate(post.existing_comments[:3], start=1):
        selected_references.append(
            {
                "id": f"existing-{index}",
                "source": post.source_url,
                "text": comment,
                "why_selected": "Provided with the post and relevant to the same discussion context.",
                "pattern_extracted": DEFAULT_PATTERNS[(index - 1) % len(DEFAULT_PATTERNS)],
                "risk_notes": "Requires originality check before pattern reuse.",
            }
        )

    evidence_quality = "saved" if selected_references else "degraded"
    if not selected_references:
        selected_references.append(
            {
                "id": "fallback-pattern-library",
                "source": "internal pattern library",
                "text": "",
                "why_selected": "No live retrieval is connected in the scaffold.",
                "pattern_extracted": "use pattern categories without copying wording",
                "risk_notes": "Evidence degraded; do not claim fresh Reddit validation.",
            }
        )

    return ReferenceAnalysis(
        post_id=post.id,
        queries=queries,
        retrieval_rationale="Queries combine topic, tone, platform, and high-engagement comment intent.",
        selected_references=selected_references,
        success_patterns=DEFAULT_PATTERNS,
        evidence_quality=evidence_quality,
    )
