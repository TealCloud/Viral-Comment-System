from __future__ import annotations

import json
from openai import OpenAI

API_KEY = "sk-lzfjbmojobpopmhiwhcimrkxvflwnzcpbngbvczkdugqhucm"
BASE_URL = "https://api.siliconflow.cn/v1"
MODEL = "Qwen/Qwen3.6-35B-A3B"

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=API_KEY, base_url=BASE_URL, timeout=120.0)
    return _client


def chat(messages: list[dict]) -> str:
    resp = get_client().chat.completions.create(
        model=MODEL, messages=messages, max_tokens=4096,
    )
    return resp.choices[0].message.content


def chat_json(messages: list[dict]) -> dict:
    text = chat(messages)
    start = text.find("{")
    end = text.rfind("}") + 1
    if start == -1 or end == 0:
        raise ValueError(f"No JSON object found in response: {text[:200]}")
    return json.loads(text[start:end])
