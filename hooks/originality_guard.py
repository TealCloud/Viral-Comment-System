from __future__ import annotations

import json
import re
import sys
from difflib import SequenceMatcher


SIMILARITY_THRESHOLD = 0.82


def normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip().lower())


def similarity(candidate: str, reference: str) -> float:
    return SequenceMatcher(None, normalize(candidate), normalize(reference)).ratio()


def check_originality(candidate: str, references: list[str]) -> dict[str, object]:
    scores = [similarity(candidate, reference) for reference in references if reference.strip()]
    max_score = max(scores, default=0.0)
    status = "blocked" if max_score >= SIMILARITY_THRESHOLD else "pass"
    return {
        "status": status,
        "max_similarity": round(max_score, 4),
        "threshold": SIMILARITY_THRESHOLD,
        "reason": "Candidate is too similar to a reference." if status == "blocked" else "Similarity is below threshold.",
    }


def main() -> None:
    if len(sys.argv) < 3:
        print(
            json.dumps(
                {"status": "needs_review", "reason": "Usage: originality_guard.py <candidate> <reference> [reference...]"},
                ensure_ascii=False,
            )
        )
        raise SystemExit(2)

    result = check_originality(sys.argv[1], sys.argv[2:])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result["status"] == "blocked" else 0)


if __name__ == "__main__":
    main()
