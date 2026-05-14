# NestOrder AI Pipeline

This public package reconstructs the AI core from the course report. The frontend and mobile app are intentionally omitted; the repository focuses on the runnable reasoning chain.

## Report-Derived Modules

1. Message cleaning
   - Removes casual chat, emoji-only lines and obvious noise.
   - Preserves task-like sentences from WeChat, email or group notices.

2. Message prioritization and summarization
   - Original design: LoRA-tuned Qwen2.5 for filtering, priority labels and one-line summaries.
   - Public package: deterministic extractor with the same output contract, so the pipeline can run without private model weights.

3. User content parsing and structuring
   - Converts natural messages into structured task events.
   - Fields include title, start time, duration, priority, category, location and recurrence.

4. DAG-style conflict detection
   - Events are ordered by time and checked with commute buffers.
   - Priority is used to decide which event should be kept and which one should be adjusted.

5. Proactive suggestion engine
   - Health guardian: detects low sleep and suggests reducing low-priority evening tasks.
   - Space-time optimizer: detects overlap and commute conflicts.
   - Environment adapter: uses weather context to generate outing reminders.

## Original Technical Intent

The report describes a chained modular LLM architecture:

```text
raw messages
  -> message filtering and priority assessment
  -> structured schedule JSON
  -> conflict detection
  -> proactive reminders and suggestions
```

This repository keeps that architecture, while replacing unavailable course-specific models with a local rule-based fallback and clear extension points for Qwen/DeepSeek style model services.

## JSON Contract

```json
{
  "title": "Submit project report",
  "start_time": "2025-06-21T09:00",
  "duration_minutes": 60,
  "priority": 1,
  "category": "study",
  "location": "305实验室",
  "recurrence": {
    "type": "single"
  },
  "reminder": true
}
```

## Extension Points

- Replace `RuleBasedExtractor` with a model-backed extractor.
- Add AutoNavi/Gaode API traffic estimates in `commute_buffer_minutes`.
- Add user-feedback learning to adjust priority and suggestion aggressiveness.
- Move extraction to on-device models for privacy-preserving deployment.
