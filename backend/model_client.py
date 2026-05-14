from __future__ import annotations

import requests
from openai import OpenAI

from config import settings


def call_cloud_model(system_prompt: str, user_content: str, max_tokens: int = 512) -> str:
    if not settings.extraction_api_key:
        raise RuntimeError("EXTRACTION_API_KEY is not configured. Copy .env.example to .env first.")

    headers = {
        "Authorization": f"Bearer {settings.extraction_api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": settings.extraction_model,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        "temperature": 0.2,
        "max_tokens": max_tokens,
    }
    response = requests.post(settings.extraction_api_url, headers=headers, json=payload, timeout=60)
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"].strip()


def call_local_model(system_prompt: str, user_content: str, stream: bool = False) -> str:
    client = OpenAI(api_key=settings.local_model_api_key, base_url=settings.local_model_base_url)
    response = client.chat.completions.create(
        model=settings.local_model_name,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_content},
        ],
        stream=stream,
    )
    if not stream:
        return response.choices[0].message.content.strip()

    chunks: list[str] = []
    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            chunks.append(content)
    return "".join(chunks).strip()

