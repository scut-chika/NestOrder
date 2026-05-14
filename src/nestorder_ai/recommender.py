from __future__ import annotations

from .schemas import ExternalContext, Suggestion, TaskEvent, UserContext

OUTING_HINTS = ["校", "医院", "公司", "实验室", "会议", "面试", "课", "店", "机场", "车站"]


def generate_suggestions(
    events: list[TaskEvent],
    user_context: UserContext | None = None,
    external_context: ExternalContext | None = None,
) -> list[Suggestion]:
    user_context = user_context or UserContext()
    external_context = external_context or ExternalContext()

    suggestions: list[Suggestion] = []
    suggestions.extend(_sleep_suggestions(events, user_context))
    suggestions.extend(_weather_suggestions(events, external_context))
    suggestions.extend(_priority_suggestions(events))
    return suggestions


def _sleep_suggestions(events: list[TaskEvent], context: UserContext) -> list[Suggestion]:
    if context.last_sleep_hours is None:
        return []
    lack = context.average_sleep_hours - context.last_sleep_hours
    delayed = context.bedtime_delay_hours >= 2
    if lack < 2 and not delayed:
        return []

    low_priority_evening = [
        event
        for event in events
        if event.priority >= 3 and event.category != "health" and event.start_dt and event.start_dt.hour >= 20
    ]
    if low_priority_evening:
        event = low_priority_evening[0]
        return [
            Suggestion(
                kind="health_guardian",
                message=f"Sleep quality is low. Consider postponing low-priority evening task '{event.title}'.",
                related_event=event.title,
                severity="warning",
            )
        ]
    return [
        Suggestion(
            kind="health_guardian",
            message="Sleep quality is low. Keep high-priority tasks, but reserve recovery time tonight.",
            severity="warning",
        )
    ]


def _weather_suggestions(events: list[TaskEvent], context: ExternalContext) -> list[Suggestion]:
    if not context.weather or "rain" not in context.weather.lower() and "雨" not in context.weather:
        return []
    result: list[Suggestion] = []
    for event in events:
        if event.location and any(hint in event.location or hint in event.title for hint in OUTING_HINTS):
            result.append(
                Suggestion(
                    kind="environment_adapter",
                    message=f"Rain is expected in {context.city or 'your city'}. Bring an umbrella for '{event.title}'.",
                    related_event=event.title,
                )
            )
    return result


def _priority_suggestions(events: list[TaskEvent]) -> list[Suggestion]:
    urgent = [event for event in events if event.priority == 1]
    if not urgent:
        return []
    return [
        Suggestion(
            kind="proactive_reminder",
            message=f"High-priority task detected: '{event.title}'. Confirm reminder and calendar insertion.",
            related_event=event.title,
            severity="critical",
        )
        for event in urgent[:3]
    ]
