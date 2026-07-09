import logging
from fastapi import APIRouter, status
from app.dependencies import CurrentUserDep, JobServiceDep, SessionDep
from app.schemas.job import JobCreateRequest, JobCreateResponse, JobStatusResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/jobs", tags=["jobs"])

@router.post("", response_model=JobCreateResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    payload: JobCreateRequest,
    session: SessionDep,
    job_service: JobServiceDep,
    current_user: CurrentUserDep,
) -> JobCreateResponse:
    job_id = await job_service.create_job(session, payload.text)
    logger.info("User '%s' created job %s", current_user, job_id)
    return JobCreateResponse(job_id=job_id)

@router.get("/{job_id}", response_model=JobStatusResponse)
async def get_job(
    job_id: str,
    session: SessionDep,
    job_service: JobServiceDep,
    current_user: CurrentUserDep,
) -> JobStatusResponse:
    return await job_service.get_job_status(session, job_id)
