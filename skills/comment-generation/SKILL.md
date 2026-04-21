# Comment Generation Skill

## Trigger

Use this skill after post understanding and reference pattern analysis are available.

## Input

- Structured post understanding.
- Reference comment patterns.
- Risk red lines.
- Platform context.
- Desired candidate count.

## Steps

1. Choose 3-5 distinct comment strategies.
2. Generate original comments based on patterns, not copied wording.
3. Keep comments grounded in post facts.
4. Avoid unsupported claims about real people or organizations.
5. Avoid identity-based insults, harassment, doxxing, or slurs.
6. Assign candidate-level metadata.
7. Send each candidate to risk and originality checks.
8. Rank passing candidates.

## Output Template

```json
{
  "post_id": "",
  "candidates": [
    {
      "text": "",
      "style": "",
      "interaction_intent": "",
      "borrowed_pattern": "",
      "why_it_may_work": "",
      "risk_assessment": {
        "offense_level": "low|medium|high",
        "misread_risk": "low|medium|high",
        "backfire_probability": "low|medium|high"
      },
      "guard_status": "pass|blocked|needs_review"
    }
  ],
  "recommended_candidate": {
    "text": "",
    "reason": ""
  }
}
```

## Failure Fallback

- If no safe candidate passes, return no recommendation.
- If reference patterns are unavailable, use the internal pattern library and mark evidence as degraded.
