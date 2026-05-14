from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any, Literal

Category = Literal["work", "study", "life", "health", "family", "other"]
RecurrenceType = Literal["single", "daily", "weekly", "monthly", "custom"]


@dataclass
class Recurrence:
    type: RecurrenceType = "single"
    detail: str | None = None
    until: str | None = None


@dataclass
class TaskEvent:
    title: str
    start_time: str | None = None
    duration_minutes: int = 60
    priority: int = 2
    category: Category = "other"
    location: str | None = None
    recurrence: Recurrence = field(default_factory=Recurrence)
    source: str | None = None
    reminder: bool = True
    confidence: float = 0.7

    @property
    def start_dt(self) -> datetime | None:
        if not self.start_time:
            return None
        try:
            return datetime.fromisoformat(self.start_time)
        except ValueError:
            return None

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["duration"] = self.duration_minutes
        return data


@dataclass
class Conflict:
    event_a: str
    event_b: str
    reason: str
    suggested_action: str


@dataclass
class Suggestion:
    kind: str
    message: str
    related_event: str | None = None
    severity: Literal["info", "warning", "critical"] = "info"


@dataclass
class UserContext:
    average_sleep_hours: float = 7.5
    last_sleep_hours: float | None = None
    bedtime_delay_hours: float = 0.0
    mood: str | None = None
    phone_usage_hours: float | None = None
    feedback_preference: Literal["conservative", "balanced", "aggressive"] = "balanced"


@dataclass
class ExternalContext:
    weather: str | None = None
    traffic_level: Literal["low", "medium", "high"] = "medium"
    city: str | None = None


@dataclass
class PipelineResult:
    extracted_tasks: list[TaskEvent]
    conflicts: list[Conflict]
    suggestions: list[Suggestion]
    trace: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "extracted_tasks": [task.to_dict() for task in self.extracted_tasks],
            "conflicts": [asdict(conflict) for conflict in self.conflicts],
            "suggestions": [asdict(suggestion) for suggestion in self.suggestions],
            "trace": self.trace,
        }
