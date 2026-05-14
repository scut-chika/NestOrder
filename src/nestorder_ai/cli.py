from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from .io_utils import (
    dump_json,
    external_context_from_dict,
    load_json,
    task_from_dict,
    user_context_from_dict,
)
from .pipeline import NestOrderPipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the NestOrder AI pipeline locally.")
    parser.add_argument("--messages", default="examples/sample_messages_zh.txt", help="Message text file.")
    parser.add_argument("--calendar", default="examples/existing_calendar.json", help="Existing calendar JSON.")
    parser.add_argument("--context", default="examples/context.json", help="User/external context JSON.")
    parser.add_argument("--output", default=None, help="Optional output JSON path.")
    parser.add_argument("--base-date", default="2025-06-20", help="Base date for relative time parsing.")
    args = parser.parse_args()

    messages = Path(args.messages).read_text(encoding="utf-8")
    calendar_data = load_json(args.calendar) if Path(args.calendar).exists() else []
    context_data = load_json(args.context) if Path(args.context).exists() else {}

    existing_events = [task_from_dict(item) for item in calendar_data]
    user_context = user_context_from_dict(context_data.get("user"))
    external_context = external_context_from_dict(context_data.get("external"))

    result = NestOrderPipeline().run(
        messages,
        existing_events=existing_events,
        user_context=user_context,
        external_context=external_context,
        base_date=date.fromisoformat(args.base_date),
    )
    print(dump_json(result.to_dict(), args.output))


if __name__ == "__main__":
    main()
