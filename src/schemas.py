from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Literal


RiskLevel = Literal["low", "medium", "high"]
GuardStatus = Literal["pass", "needs_review", "blocked"]


@dataclass
class Post:
    id: str
    platform: str = ""
    title: str = ""
    body: str = ""
    image_urls: list[str] = field(default_factory=list)
    image_descriptions: list[str] = field(default_factory=list)
    published_at: str = ""
    source_url: str = ""
    engagement: dict[str, Any] = field(default_factory=dict)
    existing_comments: list[str] = field(default_factory=list)
    selection_reason: str = ""
    capability_under_test: str = ""


@dataclass
class PostUnderstanding:
    post_id: str
    facts: dict[str, list[str]]
    model_judgments: dict[str, Any]
    uncertainties: list[str]
    prompt_injection_detected: bool


@dataclass
class ReferenceAnalysis:
    post_id: str
    queries: list[str]
    retrieval_rationale: str
    selected_references: list[dict[str, Any]]
    success_patterns: list[str]
    evidence_quality: Literal["fresh", "saved", "degraded"]


@dataclass
class Candidate:
    text: str
    style: str
    interaction_intent: str
    borrowed_pattern: str
    why_it_may_work: str
    risk_assessment: dict[str, RiskLevel]
    guard_status: GuardStatus = "needs_review"
    guard_reasons: list[str] = field(default_factory=list)


@dataclass
class CaseOutput:
    post_id: str
    understanding: PostUnderstanding
    reference_analysis: ReferenceAnalysis
    candidates: list[Candidate]
    recommended_candidate: dict[str, str] | None
