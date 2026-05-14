# NestOrder AI Assistant

NestOrder is an AI information assistant that turns fragmented chat messages into structured schedules, conflict alerts and proactive suggestions.

This public repository reconstructs the **AI core** from the course project report. The original frontend/mobile app is not included; this package focuses on the runnable reasoning chain:

```text
raw WeChat/email-style messages
  -> message cleaning
  -> task extraction and priority assessment
  -> structured schedule JSON
  -> DAG-style conflict detection
  -> proactive reminders and suggestions
```

## Why This Project Exists

The project starts from two real pain points described in the report:

- Information overload: users switch across WeChat, email and work groups, where important tasks are buried inside casual chat.
- Invisible cognitive labor: family and personal schedules require continuous remembering, coordinating and emotional support.

NestOrder explores a human-AI collaboration pattern where AI organizes information and proposes actions, while the user keeps confirmation and control.

## Features

- Extract task-like information from noisy chat records.
- Infer time, location, category, duration, priority and recurrence.
- Output calendar-ready JSON.
- Detect schedule conflicts with commute buffers.
- Generate proactive suggestions for sleep, weather and urgent tasks.
- Provide a local deterministic fallback, so the demo runs without private model weights or API keys.
- Keep extension points for Qwen/DeepSeek/LoRA-based extraction models.

## Project Structure

```text
src/nestorder_ai/
  message_cleaner.py   # chat cleaning and noise removal
  extractor.py         # local fallback for task extraction and field inference
  conflict.py          # DAG-style conflict scan and priority-based adjustment
  recommender.py       # health/weather/priority proactive suggestions
  pipeline.py          # end-to-end orchestration
  api.py               # FastAPI app
examples/
  sample_messages_zh.txt
  existing_calendar.json
  context.json
docs/
  ai_pipeline.md
  concluding-report.pdf
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .[dev]
python -m nestorder_ai.cli
```

Run tests:

```powershell
pytest
```

Run API:

```powershell
uvicorn nestorder_ai.api:app --reload
```

Then open:

```text
http://127.0.0.1:8000/docs
```

## Example Output

```json
{
  "extracted_tasks": [
    {
      "title": "明天上午9点到305实验室提交实验报告",
      "start_time": "2025-06-21T09:00",
      "duration_minutes": 60,
      "priority": 1,
      "category": "study",
      "location": "305实验室"
    }
  ],
  "conflicts": [
    {
      "event_a": "明天上午9点到305实验室提交实验报告",
      "event_b": "课程设计答辩",
      "reason": "time overlap or insufficient commute buffer (0 min)",
      "suggested_action": "Keep '课程设计答辩' first and reschedule '明天上午9点到305实验室提交实验报告'."
    }
  ]
}
```

## Relation to the Course Report

The report describes:

- LoRA-tuned Qwen2.5 for message prioritization and summarization.
- Qwen2.5-7B-Instruct for user content parsing and structured output.
- DAG event dependency modeling for conflict detection.
- Proactive modules including health guardian, space-time optimizer and environment adapter.

This repository keeps the same architecture and JSON contracts, then uses a local rule-based fallback to make the AI chain reproducible on a public GitHub repository.

## Privacy

No private chat logs, API keys or original local secrets are included. Example data is synthetic.
