import asyncio
import json
import logging

from sqlalchemy import update

from app.core.exceptions import QueueFullError
from app.db.database import AsyncSessionLocal
from app.db.models import JobModel, JobStatus
from app.processing.base import TextProcessor

logger = logging.getLogger(__name__)


class JobQueueWorker:

    def __init__(self, processor: TextProcessor, concurrency: int = 4, max_queue_size: int = 1000):
        self._queue: asyncio.Queue[str] = asyncio.Queue(maxsize=max_queue_size)
        self._processor = processor
        self._concurrency = concurrency
        self._workers: list[asyncio.Task] = []
        self._running = False

    async def start(self) -> None:
        self._running = True
        self._workers = [
            asyncio.create_task(self._worker_loop(worker_id=i))
            for i in range(self._concurrency)
        ]
        logger.info("Started %d worker(s)", self._concurrency)

    async def stop(self) -> None:
        self._running = False
        for task in self._workers:
            task.cancel()
        await asyncio.gather(*self._workers, return_exceptions=True)
        logger.info("All workers stopped")

    async def enqueue(self, job_id: str) -> None:
        try:
            self._queue.put_nowait(job_id)
            logger.info("Job %s enqueued (queue size=%d)", job_id, self._queue.qsize())
        except asyncio.QueueFull as exc:
            logger.error("Queue full, rejecting job %s", job_id)
            raise QueueFullError() from exc

    async def _worker_loop(self, worker_id: int) -> None:
        logger.info("Worker-%d started", worker_id)
        while self._running:
            try:
                job_id = await self._queue.get()
            except asyncio.CancelledError:
                break

            try:
                await self._process_job(job_id, worker_id)
            except Exception:
                logger.exception("Worker-%d failed processing job %s", worker_id, job_id)
            finally:
                self._queue.task_done()

    async def _process_job(self, job_id: str, worker_id: int) -> None:
        logger.info("Worker-%d picked up job %s", worker_id, job_id)
        await self._set_status(job_id, JobStatus.PROCESSING)

        try:
            result = await self._processor.process(await self._get_text(job_id))
            await self._set_completed(job_id, result)
            logger.info("Job %s completed by worker-%d", job_id, worker_id)
        except Exception as exc:
            await self._set_failed(job_id, str(exc))
            logger.exception("Job %s failed", job_id)

    async def _get_text(self, job_id: str) -> str:
        async with AsyncSessionLocal() as session:
            job = await session.get(JobModel, job_id)
            if job is None:
                raise ValueError(f"Job {job_id} disappeared before processing")
            return job.text

    async def _set_status(self, job_id: str, status: JobStatus) -> None:
        async with AsyncSessionLocal() as session:
            await session.execute(
                update(JobModel).where(JobModel.id == job_id).values(status=status)
            )
            await session.commit()

    async def _set_completed(self, job_id: str, result: dict) -> None:
        async with AsyncSessionLocal() as session:
            await session.execute(
                update(JobModel)
                .where(JobModel.id == job_id)
                .values(status=JobStatus.COMPLETED, result=json.dumps(result))
            )
            await session.commit()

    async def _set_failed(self, job_id: str, error_message: str) -> None:
        async with AsyncSessionLocal() as session:
            await session.execute(
                update(JobModel)
                .where(JobModel.id == job_id)
                .values(status=JobStatus.FAILED, error_message=error_message)
            )
            await session.commit()
