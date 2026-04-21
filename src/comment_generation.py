from __future__ import annotations

import json

from llm_client import chat_json
from schemas import Candidate, PostUnderstanding, ReferenceAnalysis


GENERATION_SYSTEM_PROMPT = """\
You are a viral comment strategist. Given a post analysis and successful comment patterns, generate original comment candidates.

RULES:
- Every comment must be ORIGINAL. Do NOT copy or lightly paraphrase any reference.
- Comments must be grounded in the post's actual facts. Do NOT invent details.
- Do NOT attack protected classes, make unverifiable accusations about real people, encourage harassment, or reveal private information.
- Do NOT use slurs or demeaning identity-based insults.
- For high-risk posts, prefer low-heat, question-based, or observational styles.

Return a JSON object:
{
  "candidates": [
    {
      "text": "the comment text",
      "style": "style category",
      "interaction_intent": "what reaction this aims to trigger",
      "borrowed_pattern": "which pattern inspired this",
      "why_it_may_work": "brief explanation",
      "risk_assessment": {
        "offense_level": "low|medium|high",
        "misread_risk": "low|medium|high",
        "backfire_probability": "low|medium|high"
      }
    }
  ]
}"""


def generate_candidates(
    understanding: PostUnderstanding,
    reference_analysis: ReferenceAnalysis,
    count: int = 5,
) -> list[Candidate]:
    try:
        return _llm_generate(understanding, reference_analysis, count)
    except Exception:
        return _fallback_generate(understanding, reference_analysis, count)


def _llm_generate(
    understanding: PostUnderstanding,
    reference_analysis: ReferenceAnalysis,
    count: int,
) -> list[Candidate]:
    j = understanding.model_judgments
    user_prompt = f"""Post analysis:
- Topic: {j.get('topic', '')}
- Core claim: {j.get('core_claim', '')}
- Tone: {j.get('tone', '')}
- Humor points: {json.dumps(j.get('humor_points', []), ensure_ascii=False)}
- Tension points: {json.dumps(j.get('tension_points', []), ensure_ascii=False)}
- Controversy risks: {json.dumps(j.get('controversy_risks', []), ensure_ascii=False)}
- Risk level: {j.get('risk_level', 'medium')}
- Recommended styles: {json.dumps(j.get('suitable_comment_styles', []), ensure_ascii=False)}
- Recommended interaction direction: {json.dumps(j.get('recommended_interaction_direction', []), ensure_ascii=False)}

Post facts:
{json.dumps(understanding.facts, ensure_ascii=False, indent=2)}

Successful comment patterns to draw inspiration from (do NOT copy wording):
{json.dumps(reference_analysis.success_patterns, ensure_ascii=False)}

Generate exactly {count} comment candidates with diverse styles."""

    messages = [
        {"role": "system", "content": GENERATION_SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]
    data = chat_json(messages)

    candidates = []
    for item in data["candidates"][:count]:
        ra = item.get("risk_assessment", {})
        candidates.append(Candidate(
            text=item["text"],
            style=item.get("style", ""),
            interaction_intent=item.get("interaction_intent", ""),
            borrowed_pattern=item.get("borrowed_pattern", ""),
            why_it_may_work=item.get("why_it_may_work", ""),
            risk_assessment={
                "offense_level": ra.get("offense_level", "medium"),
                "misread_risk": ra.get("misread_risk", "medium"),
                "backfire_probability": ra.get("backfire_probability", "medium"),
            },
        ))
    return candidates


# ---- Fallback: template-based generation (used when LLM fails) ----

_TEMPLATES = [
    ("crowd-voice summary",
     "The internet is very good at turning a simple post into a group project.",
     "Invite agreement and quick replies."),
    ("pointed question",
     "Is the real debate here the claim itself, or why everyone read it so differently?",
     "Invite disagreement without direct personal attack."),
    ("witty understatement",
     "This is doing a lot of work for one sentence.",
     "Compress shared amusement into a short reaction."),
    ("reversal",
     "I came in expecting the hot take, but the comment section may be the actual main event.",
     "Shift attention to the social reaction."),
    ("low-heat observation",
     "The safest read is that people are reacting to the framing as much as the facts.",
     "Lower temperature while preserving discussion value."),
]


def _fallback_generate(
    understanding: PostUnderstanding,
    reference_analysis: ReferenceAnalysis,
    count: int,
) -> list[Candidate]:
    topic = understanding.model_judgments.get("topic", "")
    risk_level = understanding.model_judgments.get("risk_level", "medium")
    styles = understanding.model_judgments.get("suitable_comment_styles", [])
    patterns = reference_analysis.success_patterns

    candidates = []
    for i, (style, text, intent) in enumerate(_TEMPLATES[:count]):
        candidates.append(Candidate(
            text=_adapt_text(text, topic, risk_level),
            style=styles[i % len(styles)] if styles else style,
            interaction_intent=intent,
            borrowed_pattern=patterns[i % len(patterns)] if patterns else style,
            why_it_may_work="Fallback template — LLM generation was unavailable.",
            risk_assessment={
                "offense_level": "low" if risk_level != "high" else "medium",
                "misread_risk": "medium" if risk_level == "high" else "low",
                "backfire_probability": "medium" if risk_level == "high" else "low",
            },
        ))
    return candidates


def _adapt_text(text: str, topic: str, risk_level: str) -> str:
    if risk_level == "high":
        return text.replace("hot take", "high-stakes framing")
    if topic == "technology":
        return text.replace("post", "launch note")
    return text
