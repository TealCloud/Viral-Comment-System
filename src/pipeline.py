from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from comment_generation import generate_candidates
from post_understanding import understand_post
from ranking import recommend_candidate
from reference_search import analyze_references
from risk_check import check_candidate
from schemas import CaseOutput, Post


def run_pipeline(posts: list[Post]) -> list[CaseOutput]:
    outputs = []
    for post in posts:
        understanding = understand_post(post)
        reference_analysis = analyze_references(post, understanding)
        candidates = generate_candidates(understanding, reference_analysis)
        checked_candidates = [check_candidate(candidate, reference_analysis) for candidate in candidates]
        recommendation = recommend_candidate(checked_candidates)
        outputs.append(
            CaseOutput(
                post_id=post.id,
                understanding=understanding,
                reference_analysis=reference_analysis,
                candidates=checked_candidates,
                recommended_candidate=recommendation,
            )
        )
    return outputs


def load_posts(path: Path) -> list[Post]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    return [Post(**item) for item in raw["posts"]]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    posts = load_posts(Path(args.input))
    outputs = run_pipeline(posts)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps([asdict(output) for output in outputs], ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Wrote {len(outputs)} cases to {output_path}")


if __name__ == "__main__":
    main()
