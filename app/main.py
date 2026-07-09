import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api import auth, jobs
from app.core.exceptions import AppException
from app.core.logging import setup_logging

from contextlib import asynccontextmanager

from app.db.database import init_db
from app.processing.text_processor import MockTextProcessor
from app.services.worker import JobQueueWorker
from app.services.job_service import JobService
from app.config import settings


setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up application...")
    await init_db()

    processor = MockTextProcessor()
    worker = JobQueueWorker(
        processor=processor,
        concurrency=settings.worker_concurrency,
        max_queue_size=settings.queue_max_size,
    )
    job_service = JobService(worker=worker)

    app.state.worker = worker
    app.state.job_service = job_service

    await worker.start()
    logger.info("Worker started.")

    yield

    logger.info("Shutting down application...")
    await worker.stop()
    logger.info("Worker stopped.")


app = FastAPI(title="Text Processing Service", lifespan=lifespan)
app.include_router(auth.router)
app.include_router(jobs.router)


@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    logger.warning("AppException: %s (path=%s)", exc.message, request.url.path)
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
