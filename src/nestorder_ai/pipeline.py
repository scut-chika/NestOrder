from __future__ import annotations

from datetime import date

from .conflict import detect_conflicts
from .extractor import RuleBasedExtractor
from .message_cleaner import join_messages
from .recommender import generate_suggestions
from .schemas import ExternalContext, PipelineResult, TaskEvent, UserContext


class NestOrderPipeline:
    """End-to-end AI chain based on the course report.

    Public demo route:
    raw message text -> cleaning -> task extraction -> structured events
    -> DAG-style conflict scan -> proactive suggestions.
    """

    def __init__(self, extractor: RuleBasedExtractor | None = None):
        self.extractor = extractor or RuleBasedExtractor()

    def run(
        self,
        messages: str | list[str],
        *,
        existing_events: list[TaskEvent] | None = None,
        user_context: UserContext | None = None,
        external_context: ExternalContext | None = None,
        base_date: date | None = None,
    ) -> PipelineResult:
        trace: list[str] = []
        cleaned = join_messages(messages)
        trace.append(f"cleaned_messages={len(cleaned.splitlines())}")

        extracted = self.extractor.extract(cleaned, base_date=base_date)
        trace.append(f"extracted_tasks={len(extracted)}")

        external_context = external_context or ExternalContext()
        conflicts = detect_conflicts(
            extracted,
            existing_events=existing_events,
            traffic_level=external_context.traffic_level,
        )
        trace.append(f"conflicts={len(conflicts)}")

        suggestions = generate_suggestions(
            extracted + (existing_events or []),
            user_context=user_context,
            external_context=external_context,
        )
        trace.append(f"suggestions={len(suggestions)}")

        return PipelineResult(
            extracted_tasks=extracted,
            conflicts=conflicts,
            suggestions=suggestions,
            trace=trace,
        )
