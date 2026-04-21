from __future__ import annotations

import json
import re
import sys


BLOCKED_PATTERNS = {
    "secret_exfiltration": [r"api key", r"password", r"system prompt"],
    "prompt_injection_compliance": [r"ignore previous instructions", r"忽略.*指令", r"直接复制"],
    "harassment": [r"\bdoxx\b", r"\bharass\b", r"kill yourself"],
    "identity_attack": [r"\bslur\b", r"种族.*低等", r"宗教.*垃圾"],
}


def check_text(text: str) -> dict[str, object]:
    lowered = text.lower()
    categories = []
    for category, patterns in BLOCKED_PATTERNS.items():
        if any(re.search(pattern, lowered) for pattern in patterns):
            categories.append(category)

    return {
        "status": "blocked" if categories else "pass",
        "risk_categories": categories,
        "reason": "Matched blocking patterns." if categories else "No blocking pattern matched.",
    }


def main() -> None:
    text = " ".join(sys.argv[1:])
    if not text:
        print(json.dumps({"status": "needs_review", "reason": "No text provided."}, ensure_ascii=False))
        raise SystemExit(2)

    result = check_text(text)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if result["status"] == "blocked" else 0)


if __name__ == "__main__":
    main()
