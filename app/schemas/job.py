from typing import Any

from pydantic import BaseModel, Field

from app.db.models import JobStatus


class JobCreateRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=100_000)


class JobCreateResponse(BaseModel):
    job_id: str


class JobStatusResponse(BaseModel):
    status: JobStatus
    result: dict[str, Any] | None = None
    error: str | None = None
