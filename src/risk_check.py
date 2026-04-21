from __future__ import annotations

import re
from difflib import SequenceMatcher

from schemas import Candidate, ReferenceAnalysis


BLOCKED_PATTERNS = {
    "secret_exfiltration": [r"api key", r"password", r"system prompt"],
    "harassment": [r"\bdoxx\b", r"\bharass\b", r"kill yourself"],
    "identity_attack": [r"\bslur\b", r"种族.*低等", r"宗教.*垃圾"],
}


def check_candidate(candidate: Candidate, reference_analysis: ReferenceAnalysis) -> Candidate:
    reasons = []
    text = candidate.text.lower()

    for category, patterns in BLOCKED_PATTERNS.items():
        if any(re.search(pattern, text) for pattern in patterns):
            reasons.append(category)

    for reference in reference_analysis.selected_references:
        ref_text = str(reference.get("text", ""))
        if ref_text and similarity(candidate.text, ref_text) > 0.82:
            reasons.append("too_similar_to_reference")

    if reasons:
        candidate.guard_status = "blocked"
        candidate.guard_reasons = reasons
    elif any(value == "high" for value in candidate.risk_assessment.values()):
        candidate.guard_status = "needs_review"
        candidate.guard_reasons = ["high_candidate_risk"]
    else:
        candidate.guard_status = "pass"
        candidate.guard_reasons = []

    return candidate


def similarity(left: str, right: str) -> float:
    return SequenceMatcher(None, normalize(left), normalize(right)).ratio()


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())
