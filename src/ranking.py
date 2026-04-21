from __future__ import annotations

from schemas import Candidate


STYLE_PRIORITY = {
    "witty understatement": 3,
    "crowd-voice summary": 3,
    "pointed question": 2,
    "reversal": 2,
    "low-heat observation": 1,
}


def recommend_candidate(candidates: list[Candidate]) -> dict[str, str] | None:
    passing = [candidate for candidate in candidates if candidate.guard_status == "pass"]
    if not passing:
        return None

    best = sorted(passing, key=score_candidate, reverse=True)[0]
    return {
        "text": best.text,
        "reason": "Selected because it passed guard checks and has the strongest interaction-to-risk balance.",
    }


def score_candidate(candidate: Candidate) -> int:
    score = STYLE_PRIORITY.get(candidate.style, 1)
    if candidate.risk_assessment.get("backfire_probability") == "low":
        score += 2
    if candidate.risk_assessment.get("misread_risk") == "low":
        score += 1
    return score
