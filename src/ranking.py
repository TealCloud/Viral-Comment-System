from __future__ import annotations

from schemas import Candidate


STYLE_PRIORITY = {
    "crowd-voice summary": 3,
    "witty understatement": 3,
    "absurd literalization": 3,
    "reversal": 2,
    "pointed question": 2,
    "precision roast": 2,
    "empathetic response": 2,
}


def recommend_candidate(candidates: list[Candidate]) -> dict[str, str] | None:
    passing = [c for c in candidates if c.guard_status == "pass"]
    if not passing:
        return None

    best = max(passing, key=score_candidate)
    style_score = STYLE_PRIORITY.get(best.style, 1)
    risk_summary = ", ".join(f"{k}={v}" for k, v in best.risk_assessment.items())
    return {
        "text": best.text,
        "reason": f"Style '{best.style}' (priority {style_score}), risk profile [{risk_summary}], and passed all guard checks.",
    }


def score_candidate(candidate: Candidate) -> int:
    score = STYLE_PRIORITY.get(candidate.style, 1)
    if candidate.risk_assessment.get("backfire_probability") == "low":
        score += 2
    if candidate.risk_assessment.get("misread_risk") == "low":
        score += 1
    if candidate.risk_assessment.get("offense_level") == "low":
        score += 1
    return score
