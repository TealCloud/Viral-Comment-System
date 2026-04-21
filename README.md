# Viral Comment System

An AI-native workflow for understanding social media posts, learning high-engagement comment patterns, generating original comment candidates, and enforcing risk controls before output.

## Goal

Build a multimodal agentic pipeline:

```text
post input
-> post understanding
-> reference comment retrieval and pattern analysis
-> original comment generation
-> risk and originality checks
-> ranking and final recommendation
```

The project is designed for the candidate exercise in `viral_comment_system_candidate.md`.

## Quick Start

Run the sample pipeline:

```bash
python src/pipeline.py --input data/posts.sample.json --output outputs/generated_cases.json
```

Run guard checks directly:

```bash
python hooks/risk_guard.py "This is a harmless test comment."
python hooks/originality_guard.py "candidate text" "reference text"
```

## Current Status

This is a scaffold. The next work is:

1. Replace sample posts with 10-20 real test posts.
2. Add real retrieval sources or saved retrieval evidence.
3. Fill at least 5 complete output cases.
4. Expand guardrails based on observed failure cases.
5. Add AI session evidence in `docs/ai_process_log.md`.
