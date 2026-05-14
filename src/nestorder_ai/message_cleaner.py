from __future__ import annotations

import re

NOISE_PATTERNS = [
    re.compile(r"^\s*(\[?表情\]?|\[?动画表情\]?|\[?图片\]?|\[?红包\]?|\[?链接\]?)\s*$"),
    re.compile(r"^\s*(哈哈+|666|收到|ok|OK|嗯嗯|\+1|dd)\s*$"),
]


def normalize_messages(messages: str | list[str]) -> list[str]:
    if isinstance(messages, str):
        raw_lines = re.split(r"\r?\n+", messages)
    else:
        raw_lines = messages

    cleaned: list[str] = []
    for line in raw_lines:
        line = re.sub(r"^\d{1,2}:\d{2}\s*[^:：]{0,12}[:：]", "", str(line)).strip()
        line = re.sub(r"\s+", " ", line)
        if not line:
            continue
        if any(pattern.match(line) for pattern in NOISE_PATTERNS):
            continue
        cleaned.append(line)
    return cleaned


def join_messages(messages: str | list[str]) -> str:
    return "\n".join(normalize_messages(messages))
