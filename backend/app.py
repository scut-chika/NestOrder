from __future__ import annotations

from datetime import date

from fastapi import FastAPI
from pydantic import BaseModel, Field

from nestorder_ai.io_utils import external_context_from_dict, task_from_dict, user_context_from_dict
from nestorder_ai.pipeline import NestOrderPipeline

app = FastAPI(title="NestOrder AI Core", version="0.1.0")


class PipelineRequest(BaseModel):
    messages: str | list[str]
    existing_events: list[dict] = Field(default_factory=list)
    user_context: dict = Field(default_factory=dict)
    external_context: dict = Field(default_factory=dict)
    base_date: str = "2025-06-20"


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/pipeline")
def run_pipeline(payload: PipelineRequest) -> dict:
    result = NestOrderPipeline().run(
        payload.messages,
        existing_events=[task_from_dict(item) for item in payload.existing_events],
        user_context=user_context_from_dict(payload.user_context),
        external_context=external_context_from_dict(payload.external_context),
        base_date=date.fromisoformat(payload.base_date),
    )
    return result.to_dict()
