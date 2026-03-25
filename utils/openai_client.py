import json
import os
from typing import Any, Dict, Optional

import requests


class OpenAIError(RuntimeError):
    pass


def chat_json(
    *,
    system_prompt: str,
    user_prompt: str,
    json_schema: Optional[Dict[str, Any]] = None,
    temperature: float = 0.4,
    timeout_s: int = 90,
) -> Dict[str, Any]:
    """
    Calls OpenAI Responses API (preferred) if available via env, otherwise falls back
    to Chat Completions compatible endpoint style.
    Returns parsed JSON object (dict).
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise OpenAIError("Missing OPENAI_API_KEY in environment.")

    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Use Chat Completions style for broad compatibility.
    url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1/chat/completions")
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    response_format: Dict[str, Any] = {"type": "json_object"}
    if json_schema:
        # Many deployments accept json_schema under "json_schema"; if unsupported,
        # the model will still be constrained by prompt + json_object.
        response_format = {
            "type": "json_schema",
            "json_schema": {"name": "blog_payload", "schema": json_schema},
        }

    body: Dict[str, Any] = {
        "model": model,
        "temperature": temperature,
        "response_format": response_format,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    }

    try:
        r = requests.post(url, headers=headers, json=body, timeout=timeout_s)
    except requests.RequestException as e:
        raise OpenAIError(f"OpenAI request failed: {e}") from e

    if r.status_code >= 400:
        raise OpenAIError(f"OpenAI HTTP {r.status_code}: {r.text}")

    data = r.json()
    try:
        content = data["choices"][0]["message"]["content"]
    except Exception as e:
        raise OpenAIError(f"Unexpected OpenAI response shape: {data}") from e

    try:
        return json.loads(content)
    except json.JSONDecodeError as e:
        raise OpenAIError(f"Model did not return valid JSON. Raw content:\n{content}") from e

