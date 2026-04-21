from __future__ import annotations

import json
from openai import OpenAI

# ---- Fill these in ----
API_KEY = "sk-lzfjbmojobpopmhiwhcimrkxvflwnzcpbngbvczkdugqhucm"
BASE_URL = "https://api.siliconflow.cn/v1"
MODEL = "Qwen/Qwen3.5-397B-A17B"
# ------------------------

_client: OpenAI | None = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    return _client


def chat(messages: list[dict], response_format: dict | None = None) -> str:
    kwargs: dict = {"model": MODEL, "messages": messages}
    if response_format is not None:
        kwargs["response_format"] = response_format
    resp = get_client().chat.completions.create(**kwargs)
    return resp.choices[0].message.content


def chat_json(messages: list[dict]) -> dict:
    text = chat(messages, response_format={"type": "json_object"})
    return json.loads(text)
