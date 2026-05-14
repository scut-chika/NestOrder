from __future__ import annotations

import json
from pathlib import Path

from flask import Flask, Response, jsonify, request

from config import settings
from model_client import call_cloud_model, call_local_model

app = Flask(__name__)


EXTRACTION_PROMPT = """
You are an information-filtering assistant for chat records.
Extract schedule-like or task-like information from the user's messages.

Rules:
1. Ignore casual chat, emojis, shopping messages, and unrelated social content.
2. Keep only work, study, teaching-office, meeting, deadline, health, or family task items.
3. Return "NO_IMPORTANT_INFORMATION" if no task is found.
4. For each task, infer a short title, priority, category, due time, and reminder need when possible.
"""

STRUCTURING_PROMPT = """
Convert the extracted task information into a strict JSON array.
Each item should contain:
- title
- category: work | life | health | study | family | other
- priority: 1 | 2 | 3
- due_time: ISO8601 string or null
- location: string or null
- reminder: boolean
- source_summary
Return JSON only.
"""


@app.post("/process")
def process_messages():
    payload = request.get_json(silent=True) or {}
    messages = payload.get("wechat_messages") or payload.get("messages")
    session_id = payload.get("session_id", "default")

    if not messages:
        return jsonify({"error": "Missing wechat_messages/messages"}), 400

    extracted = call_cloud_model(EXTRACTION_PROMPT, str(messages), max_tokens=256)
    if extracted.strip() == "NO_IMPORTANT_INFORMATION":
        return Response("[]", mimetype="application/json")

    structured = call_local_model(STRUCTURING_PROMPT, extracted)

    result_dir = Path(settings.result_dir)
    result_dir.mkdir(parents=True, exist_ok=True)
    (result_dir / f"{session_id}.json").write_text(structured, encoding="utf-8")

    return Response(structured, mimetype="application/json")


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/mock-process")
def mock_process_messages():
    payload = request.get_json(silent=True) or {}
    messages = payload.get("wechat_messages") or payload.get("messages") or ""
    demo = [
        {
            "title": "Submit project progress report",
            "category": "work",
            "priority": 1,
            "due_time": None,
            "location": None,
            "reminder": True,
            "source_summary": str(messages)[:80],
        }
    ]
    return Response(json.dumps(demo, ensure_ascii=False), mimetype="application/json")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

