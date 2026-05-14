from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .schemas import ExternalContext, Recurrence, TaskEvent, UserContext


def load_json(path: str | Path) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump_json(data: Any, path: str | Path | None = None) -> str:
    text = json.dumps(data, ensure_ascii=False, indent=2)
    if path:
        Path(path).write_text(text + "\n", encoding="utf-8")
    return text


def task_from_dict(data: dict[str, Any]) -> TaskEvent:
    recurrence = data.get("recurrence") or {}
    return TaskEvent(
        title=data["title"],
        start_time=data.get("start_time"),
        duration_minutes=int(data.get("duration_minutes", data.get("duration", 60))),
        priority=int(data.get("priority", 2)),
        category=data.get("category", "other"),
        location=data.get("location"),
        recurrence=Recurrence(**recurrence),
        source=data.get("source"),
        reminder=bool(data.get("reminder", True)),
        confidence=float(data.get("confidence", 0.7)),
    )


def user_context_from_dict(data: dict[str, Any] | None) -> UserContext:
    return UserContext(**(data or {}))


def external_context_from_dict(data: dict[str, Any] | None) -> ExternalContext:
    return ExternalContext(**(data or {}))
