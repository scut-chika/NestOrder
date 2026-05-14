from datetime import date

from nestorder_ai import ExternalContext, NestOrderPipeline, TaskEvent, UserContext


def test_pipeline_extracts_conflicts_and_suggestions():
    messages = "明天上午9点到305实验室提交实验报告，逾期扣分\n有人喝奶茶吗"
    existing = [
        TaskEvent(
            title="课程设计答辩",
            start_time="2025-06-21T09:20",
            duration_minutes=60,
            priority=1,
            category="study",
            location="305实验室",
        )
    ]
    result = NestOrderPipeline().run(
        messages,
        existing_events=existing,
        user_context=UserContext(last_sleep_hours=5.0),
        external_context=ExternalContext(weather="rain", traffic_level="medium", city="Guangzhou"),
        base_date=date(2025, 6, 20),
    )

    assert result.extracted_tasks
    assert result.extracted_tasks[0].priority == 1
    assert result.conflicts
    assert result.suggestions
