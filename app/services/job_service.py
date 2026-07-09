import json
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import JobNotFoundError
from app.db.models import JobModel, JobStatus
from app.schemas.job import JobStatusResponse
from app.services.worker import JobQueueWorker

logger = logging.getLogger(__name__)


class JobService:

    def __init__(self, worker: JobQueueWorker):
        self._worker = worker

    async def create_job(self, session: AsyncSession, text: str) -> str:
        job = JobModel(text=text, status=JobStatus.PENDING)
        session.add(job)
        await session.commit()
        await session.refresh(job)

        await self._worker.enqueue(job.id)
        logger.info("Created job %s", job.id)
        return job.id

    async def get_job_status(self, session: AsyncSession, job_id: str) -> JobStatusResponse:
        job = await session.get(JobModel, job_id)
        if job is None:
            raise JobNotFoundError(job_id)

        result = json.loads(job.result) if job.result else None
        return JobStatusResponse(status=job.status, result=result, error=job.error_message)
