from typing import Annotated

from fastapi import Depends, Header, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import decode_access_token
from app.db.database import get_session
from app.processing.text_processor import MockTextProcessor
from app.services.job_service import JobService
from app.services.worker import JobQueueWorker
from app.config import settings

_processor = MockTextProcessor()
_worker = JobQueueWorker(
    processor=_processor,
    concurrency=settings.worker_concurrency,
    max_queue_size=settings.queue_max_size,
)
_job_service = JobService(worker=_worker)


def get_worker(request: Request) -> JobQueueWorker:
    return request.app.state.worker


def get_job_service(request: Request) -> JobService:
    return request.app.state.job_service


async def get_current_user(authorization: Annotated[str | None, Header()] = None) -> str:
    from app.core.exceptions import InvalidTokenError

    if not authorization or not authorization.startswith("Bearer "):
        raise InvalidTokenError("Missing or malformed Authorization header")

    token = authorization.removeprefix("Bearer ").strip()
    return decode_access_token(token)

SessionDep = Annotated[AsyncSession, Depends(get_session)]
CurrentUserDep = Annotated[str, Depends(get_current_user)]
JobServiceDep = Annotated[JobService, Depends(get_job_service)]
