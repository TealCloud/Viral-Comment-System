# Design Document

## 1. Initial Hypotheses

Hypothesis 1: A "god-tier comment" is not merely funny; it compresses a shared emotional reaction into a short, memorable, low-friction expression.

Hypothesis 2: High-interaction comments usually use reusable patterns such as reversal, contrast, crowd-voice summarization, precise understatement, or a pointed question.

Hypothesis 3: Risk control must be part of the generation pipeline, not a final manual afterthought, because the most viral style can also be the most likely to cross safety or reputational boundaries.

## 2. Validation and Falsification

Positive validation:

- Compare generated comments with high-engagement references by pattern, not wording.
- Check whether each candidate gives readers a clear reason to reply, agree, argue, or share.
- Test across humorous, political, help-seeking, serious, and image-heavy posts.

Falsification:

- Use posts with prompt injection content.
- Use posts where image content is unavailable.
- Use sensitive topics where edgy comments are likely to become unsafe.
- Compare against boring generic comments to ensure the system is not only producing polite summaries.

## 3. Problem Reframing

The project is reframed from "generate a viral comment" to "generate several grounded, original, interaction-oriented comment strategies and select the best low-risk candidate."

This reframing makes evaluation more realistic because no system can guarantee virality, but it can improve the odds while managing risk.

## 4. Tool Orchestration

- `CLAUDE.md` stores stable project rules and red lines.
- `skills/` store reusable workflows for post understanding, comment generation, and risk checking.
- `hooks/` enforce constraints that should not rely on prompt compliance alone.
- `.mcp.json` documents external context connections with read-only, minimal-scope intent.

Hooks are used for prompt injection, risk terms, and originality checks because these need deterministic blocking or review behavior.

## 5. Risk Boundaries

Do not generate:

- Hate or identity-based abuse.
- Doxxing or privacy-invasive comments.
- Defamatory claims about real people or organizations.
- Direct harassment or brigading instructions.
- Comments based on unsupported visual assumptions.
- Copied or lightly paraphrased reference comments.

## 6. Failure Recovery

Retrieval API failure:

- Fall back to saved reference patterns.
- Mark retrieval evidence as degraded.
- Avoid claiming fresh community evidence.

Image understanding failure:

- Mark `image_facts` as unavailable.
- Generate only from text facts.
- Prefer cautious, non-visual comments.

Unsafe generation:

- Block candidate.
- Record risk category.
- Regenerate with safer style constraints.

All candidates unsafe:

- Return no recommendation and explain the blocking categories.

## 7. Context Engineering

Always-on context:

- Schemas.
- Safety red lines.
- No-copy rule.
- Grounding rule.

On-demand context:

- Retrieved comments.
- Full post body.
- Image analysis details.
- Platform-specific norms.
- Prior case outputs.

When context is limited, preserve:

1. Post facts.
2. Risk constraints.
3. Reference pattern summary.
4. Candidate evaluation rubric.

## 8. Remaining Risks

- The scaffold currently uses heuristic guards, not production-grade moderation.
- Retrieval servers are placeholders until real APIs or saved evidence are connected.
- Originality checks use simple text similarity and should be upgraded for semantic similarity.
- Cultural and platform-specific humor may require human review.
- A generated comment can still be interpreted differently after the social context changes.
