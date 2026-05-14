# NestOrder / InfoMate AI Information Assistant

NestOrder is an AI information assistant prototype that extracts tasks and schedules from fragmented chat records, then turns them into structured calendar-ready data.

The project was developed for an AI system design course and won a university-level outstanding project award.

## Problem

Modern users switch across WeChat, email, work groups, family chats, and calendar tools. Important tasks are often mixed with casual messages, creating information overload and hidden coordination work.

NestOrder explores a lightweight flow:

```text
Chat / email / system context
        ↓
Message filtering and task extraction
        ↓
Structured JSON generation
        ↓
Calendar reminders, task pool, conflict detection, suggestions
```

## Features

- Extract schedule and task information from chat-like text.
- Classify priority and category for reminders.
- Convert unstructured messages into standard JSON.
- Support a hybrid route: cloud LLM for extraction, local model for structure generation.
- Provide a mock endpoint for demos without external API keys.

## Architecture

![Architecture](docs/architecture.png)

![Message classification example](docs/message-classification-example.png)

## Backend Demo

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy ..\.env.example .env
python app.py
```

Mock endpoint, no API key required:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:5000/mock-process -ContentType "application/json" -Body (Get-Content ..\examples\request.json -Raw)
```

Real endpoint:

```powershell
Invoke-RestMethod -Method Post http://127.0.0.1:5000/process -ContentType "application/json" -Body (Get-Content ..\examples\request.json -Raw)
```

## Tech Stack

- Python, Flask
- OpenAI-compatible local model service
- SiliconFlow-compatible cloud model API
- Qwen fine-tuning and structured output design
- DAG-style conflict-detection concept

## Documents

- `docs/concluding-report.pdf`: final course report
- `docs/training_loss.png`: fine-tuning training curve

## Security

The original course prototype contained local test keys. This public packaging removes all hard-coded secrets and uses `.env.example` placeholders instead.

