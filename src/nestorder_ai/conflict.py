from __future__ import annotations

from datetime import timedelta

from .schemas import Conflict, TaskEvent


def commute_buffer_minutes(event_a: TaskEvent, event_b: TaskEvent, traffic_level: str = "medium") -> int:
    if not event_a.location or not event_b.location or event_a.location == event_b.location:
        return 0
    base = {"low": 15, "medium": 30, "high": 45}.get(traffic_level, 30)
    return base


def detect_conflicts(
    new_events: list[TaskEvent],
    existing_events: list[TaskEvent] | None = None,
    traffic_level: str = "medium",
) -> list[Conflict]:
    events = [event for event in (existing_events or []) + new_events if event.start_dt]
    events.sort(key=lambda event: event.start_dt)
    conflicts: list[Conflict] = []
    for idx, current in enumerate(events):
        current_start = current.start_dt
        if current_start is None:
            continue
        current_end = current_start + timedelta(minutes=current.duration_minutes)
        for later in events[idx + 1 :]:
            later_start = later.start_dt
            if later_start is None:
                continue
            buffer = commute_buffer_minutes(current, later, traffic_level)
            if later_start >= current_end + timedelta(minutes=buffer):
                break
            loser, winner = rank_adjustment_target(current, later)
            conflicts.append(
                Conflict(
                    event_a=current.title,
                    event_b=later.title,
                    reason=f"time overlap or insufficient commute buffer ({buffer} min)",
                    suggested_action=f"Keep '{winner.title}' first and reschedule '{loser.title}'.",
                )
            )
    return conflicts


def rank_adjustment_target(event_a: TaskEvent, event_b: TaskEvent) -> tuple[TaskEvent, TaskEvent]:
    if event_a.priority == event_b.priority:
        return event_b, event_a
    return (event_a, event_b) if event_a.priority > event_b.priority else (event_b, event_a)
