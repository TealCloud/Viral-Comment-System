from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import asdict
from pathlib import Path

from comment_generation import generate_candidates
from post_understanding import understand_post
from ranking import recommend_candidate
from reference_search import analyze_references
from schemas import Candidate, CaseOutput, Post, ReferenceAnalysis
from web_fetcher import fetch_post_content

HOOKS_DIR = Path(__file__).resolve().parent.parent / "hooks"


def _run_hook(script: str, args: list[str]) -> dict:
    try:
        result = subprocess.run(
            [sys.executable, str(HOOKS_DIR / script), *args],
            capture_output=True, text=True, timeout=30,
        )
        return json.loads(result.stdout)
    except Exception:
        return {"status": "needs_review", "reason": "Hook execution failed."}


def run_risk_guard(candidate: Candidate) -> Candidate:
    result = _run_hook("risk_guard.py", [candidate.text])
    if result["status"] == "blocked":
        candidate.guard_status = "blocked"
        candidate.guard_reasons = result.get("risk_categories", ["risk_guard_blocked"])
    return candidate


def run_originality_guard(candidate: Candidate, reference_analysis: ReferenceAnalysis) -> Candidate:
    ref_texts = [r.get("text", "") for r in reference_analysis.selected_references if r.get("text")]
    if not ref_texts:
        return candidate
    result = _run_hook("originality_guard.py", [candidate.text, *ref_texts])
    if result["status"] == "blocked":
        candidate.guard_status = "blocked"
        candidate.guard_reasons = candidate.guard_reasons + ["too_similar_to_reference"]
    return candidate


def check_candidate_via_hooks(candidate: Candidate, reference_analysis: ReferenceAnalysis) -> Candidate:
    candidate = run_risk_guard(candidate)
    if candidate.guard_status == "blocked":
        return candidate
    candidate = run_originality_guard(candidate, reference_analysis)
    if candidate.guard_status == "blocked":
        return candidate
    if any(v == "high" for v in candidate.risk_assessment.values()):
        candidate.guard_status = "needs_review"
        candidate.guard_reasons = ["high_candidate_risk"]
    else:
        candidate.guard_status = "pass"
        candidate.guard_reasons = []
    return candidate


def enrich_post(post: Post) -> Post:
    if not post.body and post.source_url:
        data = fetch_post_content(post.source_url)
        if not post.title and data["title"]:
            post.title = data["title"]
        if data["body"]:
            post.body = data["body"]
        if not post.platform and data["platform"]:
            post.platform = data["platform"]
        if not post.published_at and data["published_at"]:
            post.published_at = data["published_at"]
        if not post.image_urls and data["image_urls"]:
            post.image_urls = data["image_urls"]
    return post


def run_pipeline(posts: list[Post]) -> list[CaseOutput]:
    outputs = []
    for post in posts:
        post = enrich_post(post)
        understanding = understand_post(post)
        reference_analysis = analyze_references(post, understanding)
        candidates = generate_candidates(understanding, reference_analysis)
        checked_candidates = [check_candidate_via_hooks(c, reference_analysis) for c in candidates]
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
